import json
import os
import tempfile
from pathlib import Path

for key in ("DATABASE_URL", "DATABASE_URL_RUNTIME", "DATABASE_URL_MIGRATE", "REDIS_URL", "RENDER"):
    os.environ[key] = ""
os.environ["DB_USE_RUNTIME_ROLE"] = "0"
os.environ["RUN_SCHEMA"] = "0"
os.environ["PF_DISABLE_RATELIMIT"] = "1"
os.environ["SECRET_KEY"] = "purefyul-demo-menu-tests-only"
os.environ["ENVIRONMENT"] = "test"
os.environ["FLASK_DEBUG"] = "0"

import db  # noqa: E402

_TMP = tempfile.TemporaryDirectory()
db.DB_PATH = Path(_TMP.name) / "demo_menu_test.sqlite3"

import pytest  # noqa: E402

import demo_menus  # noqa: E402
import nutrition_facts_repository  # noqa: E402
import startup_recovered as appmod  # noqa: E402


def _fake_lookup(name):
    if name == "honey":
        return None
    return {"ingredient": name, "nutrition_per_100g": {
        "calories": 100, "protein": 5, "carbs": 10, "fat": 2, "fiber": 3, "sugar": 4, "sodium": 50}}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(nutrition_facts_repository, "get_nutrition_facts_exact", _fake_lookup)
    with appmod.app.test_client() as test_client:
        yield test_client


def test_demo_page_renders_items_and_is_not_indexed(client):
    response = client.get("/demo/clean-eatz")
    assert response.status_code == 200
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"
    html = response.get_data(as_text=True)
    assert 'name="robots" content="noindex, nofollow"' in html
    assert "Prepared for <strong>Clean Eatz</strong>" in html
    for item in demo_menus.DEMOS["clean-eatz"]["items"]:
        assert item["name"] in html
    assert '<video src="/static/video/clean-eatz-walkthrough-v2.mp4" poster="/static/video/clean-eatz-walkthrough-poster.jpg"' in html
    # honey has no nutrition row, so it is left out of the facts sent to the page
    assert '"honey": {' not in html


def test_unknown_demo_is_404(client):
    assert client.get("/demo/not-a-shop").status_code == 404


@pytest.mark.parametrize("url,kind,src", [
    ("", None, ""),
    ("https://www.youtube.com/watch?v=abcDEF12345", "iframe", "https://www.youtube-nocookie.com/embed/abcDEF12345"),
    ("https://youtu.be/abcDEF12345", "iframe", "https://www.youtube-nocookie.com/embed/abcDEF12345"),
    ("https://vimeo.com/123456789", "iframe", "https://player.vimeo.com/video/123456789"),
    ("/static/video/demo.mp4", "file", "/static/video/demo.mp4"),
])
def test_video_links(url, kind, src):
    assert appmod._demo_video_embed(url) == (kind, src)


def test_honest_eatery_demo_has_its_own_add_ons():
    import demo_menus

    demo = demo_menus.get_demo("honest-eatery")
    assert demo is not None
    add_ons = demo_menus.add_ons_for(demo)
    assert "chicken breast" not in add_ons
    assert "whey protein" in add_ons
    # Clean Eatz still uses the shared list.
    assert demo_menus.add_ons_for(demo_menus.get_demo("clean-eatz")) == demo_menus.ADD_ONS


def test_demo_without_video_hides_the_video_box(client, monkeypatch):
    import demo_menus

    demo = dict(demo_menus.DEMOS["honest-eatery"], video_url="", video_poster="")
    monkeypatch.setitem(demo_menus.DEMOS, "honest-eatery", demo)
    response = client.get("/demo/honest-eatery")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Prepared for <strong>Honest Eatery</strong>" in html
    assert 'class="video-box"' not in html
    assert "60-second walkthrough" not in html


def test_honest_eatery_page_shows_its_video(client):
    html = client.get("/demo/honest-eatery").get_data(as_text=True)
    assert '<video src="/static/video/honest-eatery-walkthrough.mp4" poster="/static/video/honest-eatery-walkthrough-poster.jpg"' in html


def test_demo_can_rename_an_ingredient_for_its_own_menu():
    import demo_menus

    foundry = demo_menus.get_demo("protein-foundry")
    honest = demo_menus.get_demo("honest-eatery")
    assert demo_menus.display_name("bread", foundry) == "Sprouted wheat bread"
    assert demo_menus.display_name("bread", honest) == "Sourdough bread"
    assert demo_menus.display_name("banana") == "Banana"


def test_protein_foundry_and_vessel_kitchen_pages_render(client):
    for slug, business in (("protein-foundry", "Protein Foundry"), ("vessel-kitchen", "Vessel Kitchen")):
        response = client.get(f"/demo/{slug}")
        assert response.status_code == 200
        html = response.get_data(as_text=True)
        assert f"Prepared for <strong>{business}</strong>" in html
        assert response.headers.get("X-Robots-Tag") == "noindex, nofollow"


def test_protein_foundry_and_vessel_kitchen_show_their_story_videos(client):
    for slug in ("protein-foundry", "vessel-kitchen"):
        html = client.get(f"/demo/{slug}").get_data(as_text=True)
        assert f'<video src="/static/video/{slug}-story.mp4" poster="/static/video/{slug}-story-poster.jpg"' in html


@pytest.mark.parametrize("slug,business", [
    ("aubergine-kitchen", "Aubergine Kitchen"),
    ("rio-acai", "Rio Açaí"),
])
def test_new_demo_pages_render(client, slug, business):
    response = client.get(f"/demo/{slug}")
    assert response.status_code == 200
    assert response.headers["X-Robots-Tag"] == "noindex, nofollow"
    html = response.get_data(as_text=True)
    assert f"Prepared for <strong>{business}</strong>" in html
    for item in demo_menus.DEMOS[slug]["items"]:
        # Item names reach the page through tojson, which escapes accents.
        assert json.dumps(item["name"])[1:-1] in html


def test_demo_ingredients_use_known_lookup_names():
    """New demos may only use names already counted on a live demo page."""
    live = ("clean-eatz", "honest-eatery", "protein-foundry", "vessel-kitchen")
    known = set(demo_menus.ADD_ONS)
    for slug in live:
        known.update(demo_menus.all_lookup_names(demo_menus.DEMOS[slug]))
    for slug in ("aubergine-kitchen", "rio-acai"):
        unknown = set(demo_menus.all_lookup_names(demo_menus.DEMOS[slug])) - known
        assert not unknown, f"{slug}: {sorted(unknown)}"
