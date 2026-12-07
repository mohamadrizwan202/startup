import json
import os
import sqlite3
import tempfile
from pathlib import Path

import pytest


for key in (
    "DATABASE_URL",
    "DATABASE_URL_RUNTIME",
    "DATABASE_URL_MIGRATE",
    "STRIPE_SECRET_KEY",
    "STRIPE_PUBLISHABLE_KEY",
    "STRIPE_WEBHOOK_SECRET",
    "STRIPE_PRO_MONTHLY_PRICE_ID",
    "REDIS_URL",
    "RENDER",
):
    os.environ[key] = ""

os.environ["ANTHROPIC_API_KEY"] = "test-only"
os.environ["DB_USE_RUNTIME_ROLE"] = "0"
os.environ["RUN_SCHEMA"] = "0"
os.environ["PF_DISABLE_RATELIMIT"] = "1"
os.environ["ENABLE_INTERNAL_ROUTES"] = "0"
os.environ["SECRET_KEY"] = "purefyul-share-recipe-tests-only"
os.environ["ENVIRONMENT"] = "test"
os.environ["FLASK_DEBUG"] = "0"

import db  # noqa: E402


_TEST_TMPDIR = tempfile.TemporaryDirectory()

db.DB_PATH = Path(_TEST_TMPDIR.name) / "share_recipe_test.sqlite3"
db.USE_POSTGRES = False

import startup_recovered as appmod  # noqa: E402


TEST_USER = {
    "id": 81,
    "email": "share-test@example.com",
    "password_hash": "not-used",
    "created_at": "",
}
OTHER_USER_ID = 82
PID = "11111111-2222-3333-4444-555555555555"


def _create_tables():
    conn = sqlite3.connect(str(db.DB_PATH))
    try:
        for table in (
            "saved_recipes",
            "personalized_smoothie_recipe_snapshots",
            "personalized_smoothie_generations",
        ):
            conn.execute(f"DROP TABLE IF EXISTS {table}")
        conn.execute(
            """
            CREATE TABLE saved_recipes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                ingredients TEXT NOT NULL,
                nutrition_summary TEXT,
                health_goal TEXT,
                timing TEXT,
                notes TEXT,
                personalization_id TEXT,
                share_token TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX saved_recipes_share_token_uidx
            ON saved_recipes(share_token) WHERE share_token IS NOT NULL
            """
        )
        conn.execute(
            """
            CREATE UNIQUE INDEX saved_recipes_user_personalization_uidx
            ON saved_recipes(user_id, personalization_id)
            WHERE personalization_id IS NOT NULL
            """
        )
        conn.execute(
            """
            CREATE TABLE personalized_smoothie_generations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                person_id INTEGER,
                goal_slug TEXT NOT NULL,
                timing_slug TEXT NOT NULL,
                access_type TEXT NOT NULL,
                personalization_id TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE personalized_smoothie_recipe_snapshots (
                generation_id INTEGER PRIMARY KEY,
                variant TEXT NOT NULL,
                ingredient_selections TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()
    finally:
        conn.close()



def _add_recipe(user_id=TEST_USER["id"], name="Stress Relief Smoothie"):
    conn = sqlite3.connect(str(db.DB_PATH))
    try:
        cursor = conn.execute(
            """
            INSERT INTO saved_recipes
                (user_id, name, ingredients, nutrition_summary, health_goal,
                 timing, notes)
            VALUES (?, ?, ?, ?, 'stress-relief', 'morning-snack',
                    'For: Owner private note')
            """,
            (
                user_id,
                name,
                json.dumps([
                    {"id": "banana", "name": "Banana", "amount": 120,
                     "unit": "g", "weight_g": 120},
                    {"id": "oat-milk", "name": "Oat Milk", "amount": 150,
                     "unit": "ml", "weight_g": 150},
                ]),
                json.dumps({"calories": 223.4, "protein": 5.2, "carbs": 41,
                            "fat": 3.1, "fiber": 4.6}),
            ),
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def _token(recipe_id):
    conn = sqlite3.connect(str(db.DB_PATH))
    try:
        return conn.execute(
            "SELECT share_token FROM saved_recipes WHERE id = ?", (recipe_id,)
        ).fetchone()[0]
    finally:
        conn.close()


@pytest.fixture
def client(monkeypatch):
    _create_tables()
    appmod.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="purefyul-share-recipe-tests-only",
    )
    monkeypatch.setattr(
        appmod,
        "get_user_by_id",
        lambda user_id: (
            TEST_USER if int(user_id) == TEST_USER["id"] else None
        ),
    )
    with appmod.app.test_client() as test_client:
        with test_client.session_transaction() as sess:
            sess["_user_id"] = str(TEST_USER["id"])
            sess["_fresh"] = True
        yield test_client


def test_share_creates_link_and_reuses_it(client):
    recipe_id = _add_recipe()
    first = client.post(f"/api/recipes/{recipe_id}/share")
    assert first.status_code == 200
    data = first.get_json()
    token = _token(recipe_id)
    assert len(token) == 12
    assert data["url"].endswith(f"/r/stress-relief-smoothie-{token}")

    second = client.post(f"/api/recipes/{recipe_id}/share").get_json()
    assert second["url"] == data["url"]


def test_cannot_share_someone_elses_recipe(client):
    recipe_id = _add_recipe(user_id=OTHER_USER_ID)
    res = client.post(f"/api/recipes/{recipe_id}/share")
    assert res.status_code == 404
    assert _token(recipe_id) is None


def test_public_page_shows_recipe_but_not_owner(client):
    recipe_id = _add_recipe()
    client.post(f"/api/recipes/{recipe_id}/share")
    token = _token(recipe_id)
    with client.session_transaction() as sess:
        sess.clear()

    res = client.get(f"/r/stress-relief-smoothie-{token}")
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert "Stress Relief Smoothie" in html
    assert "Stress Relief" in html and "Morning Snack" in html
    assert "Banana" in html and "150 ml" in html
    assert "223" in html
    assert "Build your own, free" in html
    assert "share-test@example.com" not in html
    assert "Owner private note" not in html
    assert "noindex" in res.headers.get("X-Robots-Tag", "")
    assert 'name="robots" content="noindex' in html


def test_old_name_in_link_redirects_to_current_name(client):
    recipe_id = _add_recipe()
    client.post(f"/api/recipes/{recipe_id}/share")
    token = _token(recipe_id)
    res = client.get(f"/r/old-name-{token}")
    assert res.status_code == 301
    assert res.headers["Location"].endswith(
        f"/r/stress-relief-smoothie-{token}"
    )


def test_unknown_or_bad_link_is_404(client):
    assert client.get("/r/stress-relief-smoothie-abcdef123456").status_code == 404
    assert client.get("/r/not-a-token").status_code == 404


def test_stop_sharing_breaks_the_link(client):
    recipe_id = _add_recipe()
    client.post(f"/api/recipes/{recipe_id}/share")
    token = _token(recipe_id)
    res = client.delete(f"/api/recipes/{recipe_id}/share")
    assert res.status_code == 200
    assert _token(recipe_id) is None
    assert client.get(f"/r/stress-relief-smoothie-{token}").status_code == 404


def test_share_requires_login(client):
    recipe_id = _add_recipe()
    with client.session_transaction() as sess:
        sess.clear()
    res = client.post(f"/api/recipes/{recipe_id}/share")
    assert res.status_code in (302, 401)
    assert _token(recipe_id) is None


def test_card_image_is_a_1200x630_png(client):
    import io
    from PIL import Image

    recipe_id = _add_recipe()
    client.post(f"/api/recipes/{recipe_id}/share")
    token = _token(recipe_id)
    res = client.get(f"/r/stress-relief-smoothie-{token}/card.png")
    assert res.status_code == 200
    assert res.headers["Content-Type"] == "image/png"
    image = Image.open(io.BytesIO(res.data))
    assert image.size == (1200, 630)


def test_page_uses_card_as_preview_image(client):
    recipe_id = _add_recipe()
    client.post(f"/api/recipes/{recipe_id}/share")
    token = _token(recipe_id)
    html = client.get(
        f"/r/stress-relief-smoothie-{token}"
    ).get_data(as_text=True)
    assert (
        f'og:image" content="https://purefyul.com/r/'
        f'stress-relief-smoothie-{token}/card.png"'
    ) in html
    assert 'twitter:card" content="summary_large_image"' in html


def test_card_stops_when_sharing_stops(client):
    recipe_id = _add_recipe()
    client.post(f"/api/recipes/{recipe_id}/share")
    token = _token(recipe_id)
    client.delete(f"/api/recipes/{recipe_id}/share")
    res = client.get(f"/r/stress-relief-smoothie-{token}/card.png")
    assert res.status_code == 404


def test_lowercase_ingredient_names_are_capitalized():
    assert appmod._pretty_ingredient_name("oat milk") == "Oat Milk"
    assert appmod._pretty_ingredient_name("Almond Milk") == "Almond Milk"
