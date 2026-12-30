import os
import tempfile
from pathlib import Path

for key in ("DATABASE_URL", "DATABASE_URL_RUNTIME", "DATABASE_URL_MIGRATE", "REDIS_URL", "RENDER"):
    os.environ[key] = ""
os.environ["DB_USE_RUNTIME_ROLE"] = "0"
os.environ["RUN_SCHEMA"] = "0"
os.environ["PF_DISABLE_RATELIMIT"] = "1"
os.environ["SECRET_KEY"] = "purefyul-demo-store-tests-only"
os.environ["ENVIRONMENT"] = "test"
os.environ["FLASK_DEBUG"] = "0"

import db  # noqa: E402

_TMP = tempfile.TemporaryDirectory()
db.DB_PATH = Path(_TMP.name) / "demo_store_test.sqlite3"

import pytest  # noqa: E402

import demo_store  # noqa: E402
import nutrition_facts_repository  # noqa: E402
import startup_recovered as appmod  # noqa: E402

KNOWN = ["chickpeas", "quinoa", "spinach", "avocado", "hemp seeds", "olive oil", "Acai Berry"]
TOKEN = "test-demo-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


def _demo(**over):
    d = {
        "business": "The Vegan Club",
        "place": "Cleveland, OH",
        "menu_source": "the menu on theveganclubcle.com",
        "items": [
            {"name": "Buddha Bowl", "kind": "Bowl", "note": "Chickpeas over quinoa.",
             "ingredients": [["chickpeas", 120], ["quinoa", 90], ["spinach", 30]]},
            {"name": "Green Toast", "kind": "Toast", "ingredients": [["avocado", 70], ["olive oil", 5]]},
        ],
        "add_ons": ["hemp seeds", "unicorn dust"],
        "display_names": {"acai berry": "Açaí"},
    }
    d.update(over)
    return d


def _fake_lookup(name):
    return {"ingredient": name, "nutrition_per_100g": {
        "calories": 120, "protein": 6, "carbs": 15, "fat": 4, "fiber": 4, "sugar": 2, "sodium": 40}}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(nutrition_facts_repository, "get_nutrition_facts_exact", _fake_lookup)
    monkeypatch.setattr(demo_store, "ingredient_names", lambda: list(KNOWN))
    monkeypatch.setenv("DEMO_API_TOKEN", TOKEN)
    if db.DB_PATH.exists():
        db.DB_PATH.unlink()
    with appmod.app.test_client() as c:
        yield c


def test_clean_keeps_known_ingredients_and_refuses_unknown():
    out = demo_store.clean(_demo(), KNOWN)
    assert out["items"][0]["ingredients"] == [["chickpeas", 120], ["quinoa", 90], ["spinach", 30]]
    assert out["add_ons"] == ["hemp seeds"]                       # unknown add-ons are dropped
    assert out["display_names"] == {"Acai Berry": "Açaí"}          # matched to the exact data name
    bad = _demo(items=[{"name": "X", "ingredients": [["dragon fruit", 50], ["quinoa", 9000]]}])
    with pytest.raises(demo_store.DemoError) as exc:
        demo_store.clean(bad, KNOWN)
    msgs = " ".join(exc.value.problems)
    assert "2 to 4 menu items" in msgs and "'dragon fruit' is not in our nutrition data" in msgs
    assert "quinoa must be 1 to 600 grams" in msgs


def test_slug_rules():
    with pytest.raises(demo_store.DemoError, match="hand-made demo"):
        demo_store.check_slug("clean-eatz")
    with pytest.raises(demo_store.DemoError, match="lowercase"):
        demo_store.check_slug("Bad Slug!")
    assert demo_store.check_slug(" The-Vegan-Club-OH ") == "the-vegan-club-oh"


def test_api_needs_token(client, monkeypatch):
    assert client.get("/api/demo/ingredients").status_code == 401
    assert client.get("/api/demo/ingredients", headers={"Authorization": "Bearer nope"}).status_code == 401
    monkeypatch.delenv("DEMO_API_TOKEN")
    assert client.get("/api/demo/ingredients", headers=AUTH).status_code == 503
    monkeypatch.setenv("DEMO_API_TOKEN", TOKEN)
    assert client.get("/api/demo/ingredients", headers=AUTH).get_json() == {"ingredients": KNOWN}


def test_draft_is_private_until_published(client):
    r = client.put("/api/demo/the-vegan-club", json=_demo(), headers=AUTH)
    assert r.status_code == 200, r.get_json()
    body = r.get_json()
    assert body["status"] == "draft" and body["url"].endswith("/demo/the-vegan-club")
    assert "preview=" in body["preview_url"]
    preview = body["preview_url"].split("://", 1)[1].split("/", 1)[1]

    assert client.get("/demo/the-vegan-club").status_code == 404                 # not public yet
    assert client.get("/demo/the-vegan-club?preview=wrong").status_code == 404
    page = client.get("/" + preview)
    html = page.get_data(as_text=True)
    assert page.status_code == 200 and page.headers["X-Robots-Tag"] == "noindex, nofollow"
    assert "Draft preview." in html and "Prepared for <strong>The Vegan Club</strong>" in html
    assert "Buddha Bowl" in html and 'id="story-canvas"' in html and "js/demo_story.js" in html
    assert 'id="story-download"' in html                                           # owner can download
    assert 'id="story-sound"' in html and "Tap for sound" in html                   # sound starts on a tap
    assert "vendor/kokoro/kokoro.web.js" in html                                    # recorded voice, owner only
    csp = page.headers["Content-Security-Policy"]
    assert "'wasm-unsafe-eval'" in csp and "https://huggingface.co" in csp and "https://cdn.jsdelivr.net" in csp

    assert client.post("/api/demo/the-vegan-club/publish", headers=AUTH).get_json()["status"] == "published"
    live = client.get("/demo/the-vegan-club").get_data(as_text=True)
    assert "Draft preview." not in live and 'id="story-canvas"' in live
    assert 'id="story-download"' not in live                                       # visitors just watch
    assert "kokoro" not in live
    live_csp = client.get("/demo/the-vegan-club").headers["Content-Security-Policy"]
    assert "wasm-unsafe-eval" not in live_csp and "huggingface" not in live_csp and "jsdelivr" not in live_csp

    # editing keeps it published and the same preview link
    r2 = client.put("/api/demo/the-vegan-club", json=_demo(business="The Vegan Club CLE"), headers=AUTH)
    assert r2.get_json()["status"] == "published" and r2.get_json()["preview_url"] == body["preview_url"]
    assert client.post("/api/demo/the-vegan-club/unpublish", headers=AUTH).get_json()["status"] == "draft"
    assert client.get("/demo/the-vegan-club").status_code == 404


def test_api_refuses_bad_demos_with_reasons(client):
    r = client.put("/api/demo/clean-eatz", json=_demo(), headers=AUTH)
    assert r.status_code == 422 and "hand-made demo" in r.get_json()["problems"][0]
    r = client.put("/api/demo/new-shop", json=_demo(items=[]), headers=AUTH)
    assert r.status_code == 422 and any("menu items" in p for p in r.get_json()["problems"])
    assert client.post("/api/demo/nobody/publish", headers=AUTH).status_code == 404


def test_hand_made_demos_unchanged(client):
    html = client.get("/demo/clean-eatz").get_data(as_text=True)
    assert "clean-eatz-walkthrough-v2.mp4" in html and 'id="story-canvas"' not in html


HUMAN = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Safari/604.1"}


def test_opens_are_counted_for_people_on_the_published_page_only(client):
    """The Growth Agent shows "Opened 2×" from these counts (GET /api/demo/views)."""
    r = client.put("/api/demo/views-cafe-provo", json=_demo(), headers=AUTH)
    preview = r.get_json()["preview_url"].split("localhost", 1)[1]
    client.post("/api/demo/views-cafe-provo/publish", headers=AUTH)
    seen = "/demo/views-cafe-provo/seen"
    page = client.get("/demo/views-cafe-provo", headers=HUMAN).get_data(as_text=True)
    assert seen in page and seen not in client.get(preview, headers=HUMAN).get_data(as_text=True)   # not the owner's preview
    assert client.post(seen, headers=HUMAN).status_code == 204    # opening alone counts nothing; using the page does
    client.post(seen, headers=HUMAN)
    for ua in ("Mozilla/5.0 (compatible; Googlebot/2.1)", "facebookexternalhit/1.1", "Slackbot-LinkExpanding 1.0",
               "python-requests/2.32", "Mozilla/5.0 Proofpoint URL scanner", ""):
        client.post(seen, headers={"User-Agent": ua})  # bots and scanners: not counted
    assert client.post("/demo/no-such-demo/seen", headers=HUMAN).status_code == 204
    r = client.get("/api/demo/views?slugs=views-cafe-provo,not-there,Bad%20Slug", headers=AUTH)
    data = r.get_json()["views"]
    assert data["views-cafe-provo"]["views"] == 2 and data["views-cafe-provo"]["last_viewed_at"]
    assert set(data) == {"views-cafe-provo"}
    assert client.get("/api/demo/views?slugs=views-cafe-provo").status_code == 401   # private


def test_counting_never_breaks_the_page(client, monkeypatch):
    client.put("/api/demo/views-safe", json=_demo(), headers=AUTH)
    client.post("/api/demo/views-safe/publish", headers=AUTH)
    def broken(*a, **k):
        raise RuntimeError("column view_count does not exist")
    monkeypatch.setattr(demo_store, "_run", broken)
    assert demo_store.record_view("views-safe", HUMAN["User-Agent"]) is False
    assert demo_store.views(["views-safe"]) == {}


def test_dish_numbers_for_the_emails_match_the_page(client):
    d = _demo()
    d["items"].append({"name": "Side Salad", "note": "Dressing not counted yet.", "ingredients": [["spinach", 100]]})
    client.put("/api/demo/numbers-cafe", json=d, headers=AUTH)
    got = client.get("/api/demo/numbers?slugs=numbers-cafe,not-there", headers=AUTH).get_json()["numbers"]
    assert got["numbers-cafe"] == [{"name": "Buddha Bowl", "calories": 288, "protein": 14},     # 240 g x 120 / 100
                                   {"name": "Green Toast", "calories": 90, "protein": 4}]
    assert got["not-there"] == []
    assert client.get("/api/demo/numbers?slugs=numbers-cafe").status_code == 401
