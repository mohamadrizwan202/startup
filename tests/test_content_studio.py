import json
import os
import tempfile
from pathlib import Path

for key in ("DATABASE_URL", "DATABASE_URL_RUNTIME", "DATABASE_URL_MIGRATE", "REDIS_URL", "RENDER"):
    os.environ[key] = ""
os.environ["DB_USE_RUNTIME_ROLE"] = "0"
os.environ["RUN_SCHEMA"] = "0"
os.environ["PF_DISABLE_RATELIMIT"] = "1"
os.environ["SECRET_KEY"] = "purefyul-content-studio-tests-only"
os.environ["ENVIRONMENT"] = "test"
os.environ["FLASK_DEBUG"] = "0"

import db  # noqa: E402

_TMP = tempfile.TemporaryDirectory()
db.DB_PATH = Path(_TMP.name) / "content_studio_test.sqlite3"

import pytest  # noqa: E402

import content_studio as cs  # noqa: E402
import startup_recovered as appmod  # noqa: E402

RECIPE = {
    "display_name": "Tuna Chickpea Salad Jar",
    "format": "salad-jar",
    "goal": "muscle-health",
    "timing": "lunch",
    "batch": {"weight_g": 380, "nutrition": {
        "calories": 320.6, "protein": 25.8, "carbs": 20.1, "fat": 14.2, "fiber": 7.1, "sugar": 4.0}},
    "ingredients": [
        {"display_name": "Canned Light Tuna", "weight_g": 102.0},
        {"display_name": "Canned Chickpeas", "weight_g": 76.5},
        {"display_name": "Cucumber", "weight_g": 76.5},
    ],
    "method": "Layer and chill.",
}
GOOD = {
    "caption": "Lunch, packed the night before.\nTuna Chickpea Salad Jar: 321 calories and 25.8 g protein, "
               "with 102 g tuna and 77 g chickpeas.\nBuild yours free at purefyul.com",
    "hashtags": ["#mealprep", "#saladjar", "nocook"],
    "reel": {"hook": "Lunch in a jar", "beats": ["Tuna 102 g", "Chickpeas 77 g", "Shake and eat"],
             "cta": "Build it at purefyul.com"},
    "alt_text": "A glass jar layered with tuna, chickpeas and cucumber.",
}
BAD = {
    "caption": "This detox jar has 400 calories, 40g protein and 30% less fat! Halal friendly. "
               "Shop at fakesite.com. Made with Chobani.",
    "hashtags": ["#a"] * 16,
    "reel": {"hook": "x", "beats": ["Tuna 150 g"], "cta": "y"},
    "alt_text": "",
}


def _facts():
    return cs.recipe_facts(RECIPE)


def test_recipe_facts_round_like_the_app():
    f = _facts()
    assert f["calories"] == 321
    assert f["protein_g"] == 25.8
    assert [i["grams"] for i in f["ingredients"]] == [102, 77, 77]
    assert f["format_label"] == "Salad jar" and f["goal_label"] == "Muscle Health"


def test_good_draft_passes_fact_check():
    draft = cs.parse_draft(json.dumps(GOOD))
    assert draft["hashtags"] == ["#mealprep", "#saladjar", "#nocook"]
    assert cs.check_draft(draft, _facts()) == []


def test_bad_draft_is_caught():
    problems = cs.check_draft(cs.parse_draft(json.dumps(BAD)), _facts())
    text = " ".join(problems)
    for expected in ("halal", "detox", "chobani", "percentages", "fakesite.com",
                     "400 calories is wrong", "40 g protein is wrong", "150 g does not match",
                     "3 beats", "15 hashtags"):
        assert expected in text, expected


def test_parse_draft_handles_code_fences():
    draft = cs.parse_draft("```json\n" + json.dumps(GOOD) + "\n```")
    assert draft["reel"]["beats"][0] == "Tuna 102 g"


def test_provider_choice(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    monkeypatch.delenv("CONTENT_AI_PROVIDER", raising=False)
    assert cs.configured_provider() is None
    monkeypatch.setenv("ANTHROPIC_API_KEY", "x")
    assert cs.configured_provider() == "anthropic"
    monkeypatch.setenv("GEMINI_API_KEY", "y")
    assert cs.configured_provider() == "gemini"
    monkeypatch.setenv("CONTENT_AI_PROVIDER", "anthropic")
    assert cs.configured_provider() == "anthropic"


def test_generate_retries_once_with_feedback(monkeypatch):
    calls = []

    def fake_call(system, user, provider=None):
        calls.append(user)
        return json.dumps(BAD if len(calls) == 1 else GOOD)

    monkeypatch.setattr(cs, "call_model", fake_call)
    result = cs.generate(recipe=dict(RECIPE), provider="gemini")
    assert result["ok"] is True and result["attempts"] == 2
    assert "broke these rules" in calls[1] and "halal" in calls[1]


def test_prompt_carries_only_recipe_facts_and_rules():
    system, user = cs.build_prompt(_facts())
    assert "Never invent numbers" in system and "halal" in system and "purefyul.com" in system
    assert '"calories": 321' in user


@pytest.fixture
def admin_client():
    appmod.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with appmod.app.test_client() as c:
        with c.session_transaction() as s:
            s["is_admin"] = True
        yield c


def test_studio_is_admin_only():
    appmod.app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    with appmod.app.test_client() as c:
        assert c.get("/admin/content-studio").status_code == 403
        assert c.post("/admin/content-studio/generate", json={}).status_code == 403


def test_studio_page_without_key(admin_client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = admin_client.get("/admin/content-studio")
    assert r.status_code == 200 and r.headers["X-Robots-Tag"] == "noindex, nofollow"
    html = r.get_data(as_text=True)
    assert "AI key not set" in html and "Salad jar" in html
    assert "<script nonce=" in html


def test_studio_generate_returns_checked_draft(admin_client, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test")
    monkeypatch.setattr(cs, "pick_recipe", lambda **kw: dict(RECIPE))
    monkeypatch.setattr(cs, "call_model", lambda s, u, p=None: json.dumps(GOOD))
    r = admin_client.post("/admin/content-studio/generate", json={"format": "salad-jar", "tone": "calm"})
    assert r.status_code == 200
    data = r.get_json()
    assert data["ok"] is True and data["facts"]["calories"] == 321
    assert data["draft"]["reel"]["cta"].endswith("purefyul.com")


def test_studio_generate_rejects_unknown_values(admin_client):
    r = admin_client.post("/admin/content-studio/generate", json={"format": "pizza"})
    assert r.status_code == 400


def test_studio_generate_without_key_is_clear(admin_client, monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    r = admin_client.post("/admin/content-studio/generate", json={})
    assert r.status_code == 503 and "GEMINI_API_KEY" in r.get_json()["message"]
