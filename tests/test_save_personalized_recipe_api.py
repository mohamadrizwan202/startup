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
os.environ["SECRET_KEY"] = "purefyul-save-personalized-tests-only"
os.environ["ENVIRONMENT"] = "test"
os.environ["FLASK_DEBUG"] = "0"

import db  # noqa: E402


_TEST_TMPDIR = tempfile.TemporaryDirectory()

db.DB_PATH = Path(_TEST_TMPDIR.name) / "save_personalized_test.sqlite3"
db.USE_POSTGRES = False

import startup_recovered as appmod  # noqa: E402


TEST_USER = {
    "id": 81,
    "email": "save-personalized-test@example.com",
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
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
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


def _add_generation(user_id=TEST_USER["id"], pid=PID, with_snapshot=True):
    conn = sqlite3.connect(str(db.DB_PATH))
    try:
        cursor = conn.execute(
            """
            INSERT INTO personalized_smoothie_generations
                (user_id, person_id, goal_slug, timing_slug, access_type,
                 personalization_id)
            VALUES (?, 1, 'gut-health', 'morning-snack', 'free_trial', ?)
            """,
            (user_id, pid),
        )
        if with_snapshot:
            conn.execute(
                """
                INSERT INTO personalized_smoothie_recipe_snapshots
                    (generation_id, variant, ingredient_selections)
                VALUES (?, 'a', ?)
                """,
                (
                    cursor.lastrowid,
                    json.dumps([
                        {"id": "kefir", "amount": 83, "unit": "ml"},
                        {"id": "kiwi", "amount": 50, "unit": "g"},
                        {"id": "oats", "amount": 19, "unit": "g"},
                    ]),
                ),
            )
        conn.commit()
    finally:
        conn.close()


def _saved_rows():
    conn = sqlite3.connect(str(db.DB_PATH))
    conn.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM saved_recipes ORDER BY id"
        )]
    finally:
        conn.close()


def _fake_rebuild(generation, snapshot):
    return {
        "ingredients": [
            {"id": item["id"], "display_name": item["id"].title(),
             "amount": item["amount"], "unit": item["unit"],
             "weight_g": item["amount"]}
            for item in snapshot["ingredient_selections"]
        ],
        "batch": {
            "weight_g": 152.0,
            "nutrition": {"calories": 250.4, "protein": 9.7, "carbs": 39.9,
                          "fat": 7.3, "fiber": 8.0, "sugar": 15.4,
                          "sodium": 40.0},
        },
    }


@pytest.fixture
def client(monkeypatch):
    _create_tables()
    appmod.app.config.update(
        TESTING=True,
        WTF_CSRF_ENABLED=False,
        SECRET_KEY="purefyul-save-personalized-tests-only",
    )
    monkeypatch.setattr(
        appmod,
        "get_user_by_id",
        lambda user_id: (
            TEST_USER if int(user_id) == TEST_USER["id"] else None
        ),
    )
    monkeypatch.setattr(appmod, "get_user_plan", lambda *a, **k: "pro")
    monkeypatch.setattr(
        appmod, "_rebuild_personalized_recipe_for_save", _fake_rebuild
    )

    with appmod.app.test_client() as test_client:
        with test_client.session_transaction() as sess:
            sess["_user_id"] = str(TEST_USER["id"])
            sess["_fresh"] = True
        yield test_client


def _save(client, **overrides):
    body = {"personalization_id": PID, "name": "Kiwi Kefir Calm"}
    body.update(overrides)
    return client.post("/api/recipes/personalized", json=body)


def test_free_user_gets_upgrade_prompt(client, monkeypatch):
    _add_generation()
    monkeypatch.setattr(appmod, "get_user_plan", lambda *a, **k: "free")

    response = _save(client)

    assert response.status_code == 403
    assert response.get_json()["error"] == "upgrade_required"
    assert _saved_rows() == []


def test_only_personalized_smoothies_can_be_saved(client):
    response = client.post(
        "/api/recipes/personalized",
        json={"name": "Base meal", "ingredients": [{"name": "Banana"}]},
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "personalization_required"


def test_name_is_required(client):
    _add_generation()
    response = _save(client, name="   ")

    assert response.status_code == 400
    assert response.get_json()["error"] == "name_required"


def test_cannot_save_another_users_smoothie(client):
    _add_generation(user_id=OTHER_USER_ID)

    response = _save(client)

    assert response.status_code == 404
    assert _saved_rows() == []


def test_missing_snapshot_asks_for_update(client):
    _add_generation(with_snapshot=False)

    response = _save(client)

    assert response.status_code == 409
    assert response.get_json()["error"] == "snapshot_missing"


def test_save_uses_server_recipe_not_client_data(client):
    _add_generation()

    response = _save(
        client,
        ingredients=[{"name": "Fake", "amount": 999}],
        nutrition_summary={"calories": 1},
    )

    assert response.status_code == 200
    body = response.get_json()
    assert body["success"] is True and body["updated"] is False

    rows = _saved_rows()
    assert len(rows) == 1
    row = rows[0]
    assert row["personalization_id"] == PID
    assert row["health_goal"] == "gut-health"
    assert row["timing"] == "morning-snack"
    ingredients = json.loads(row["ingredients"])
    assert [item["id"] for item in ingredients] == ["kefir", "kiwi", "oats"]
    assert json.loads(row["nutrition_summary"])["calories"] == 250.4


def test_saving_again_updates_the_same_row(client):
    _add_generation()

    assert _save(client).status_code == 200
    response = _save(client, name="Renamed Smoothie")

    assert response.status_code == 200
    assert response.get_json()["updated"] is True
    rows = _saved_rows()
    assert len(rows) == 1
    assert rows[0]["name"] == "Renamed Smoothie"


def test_duplicate_name_on_another_smoothie_is_rejected(client):
    _add_generation()
    other_pid = "99999999-2222-3333-4444-555555555555"
    _add_generation(pid=other_pid)

    assert _save(client).status_code == 200
    response = _save(client, personalization_id=other_pid)

    assert response.status_code == 409
    assert response.get_json()["error"] == "duplicate_name"
    assert len(_saved_rows()) == 1


def test_saving_rebuilds_a_personalized_format_recipe_as_that_format(
    monkeypatch,
):
    import food_format_recipes
    import goal_preset_recipe

    calls = {}

    def fake_format_build(**kwargs):
        calls["format"] = kwargs
        return {"format": kwargs["food_format"]}

    def fake_smoothie_build(**kwargs):
        calls["smoothie"] = kwargs
        return {"format": "smoothie"}

    monkeypatch.setattr(
        food_format_recipes,
        "build_personalized_food_format_recipe",
        fake_format_build,
    )
    monkeypatch.setattr(
        goal_preset_recipe,
        "build_personalized_goal_preset_recipe",
        fake_smoothie_build,
    )
    selections = [
        {"id": "oats", "amount": 16.0},
        {"id": "walnuts", "amount": 11.0},
        {"id": "dates", "amount": 12.0},
    ]
    generation = {"goal_slug": "brain-focus", "timing_slug": "morning-snack"}

    recipe = appmod._rebuild_personalized_recipe_for_save(
        generation,
        {"variant": "energy-bites/a", "ingredient_selections": selections},
    )

    assert recipe == {"format": "energy-bites"}
    assert calls["format"] == {
        "food_format": "energy-bites",
        "goal": "brain-focus",
        "timing": "morning-snack",
        "variant": "a",
        "ingredient_selections": selections,
    }
    assert "smoothie" not in calls

    smoothie = appmod._rebuild_personalized_recipe_for_save(
        generation,
        {"variant": "b", "ingredient_selections": selections},
    )
    assert smoothie == {"format": "smoothie"}
    assert calls["smoothie"]["variant"] == "b"


def test_saved_personalized_payload_keeps_type_and_method():
    _ingredients, summary = appmod._saved_recipe_payload({
        "format": "overnight-oats",
        "method": "Stir everything together and chill overnight.",
        "ingredients": [],
        "batch": {"weight_g": 280, "nutrition": {"calories": 300}},
    })
    assert summary["recipe_format"] == "overnight-oats"
    assert summary["method"] == "Stir everything together and chill overnight."

    _ingredients, smoothie = appmod._saved_recipe_payload({
        "ingredients": [],
        "batch": {"weight_g": 300, "nutrition": {}},
    })
    assert smoothie["recipe_format"] == "smoothie"
    assert "method" not in smoothie
