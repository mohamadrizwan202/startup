"""The business homepage, the public example menu and the "Send us your menu" form."""
import json
import re

from test_home_redesign import appmod, db

import menus
import nutrition_facts_repository
import pytest

# The live site's values on Dec 28, 2026: calories, protein, carbs, fat, fiber, sugar, sodium per 100 g
LIVE = {
    "whole wheat tortilla": "310/9.8/45.9/9.8/9.8/2.4/617", "chicken breast": "165/31/0/3.6/0/0/74",
    "hummus": "237/7.8/15/17.8/5.5/0.6/426", "spinach": "23/2.9/3.6/0.4/2.2/0.4/79",
    "tomatoes": "18/0.9/3.9/0.2/1.2/2.6/5", "cucumber": "16/0.7/4/0.1/0.5/1.7/2",
    "brown rice": "111/2.6/23/0.9/1.8/0.4/5", "broccoli": "34/2.8/7/0.4/2.6/1.5/33",
    "olive oil": "884/0/0/100/0/0/2", "bread": "265/9/49/3.2/2.7/5.7/681", "avocado": "160/2/8.53/14.66/6.7/0.66/7",
    "egg": "155/13/1.1/11/0/1.1/124", "cherry tomatoes": "15/0.8/3.5/0.1/1.1/2.4/3",
    "bell peppers": "20/0.9/4.6/0.2/1.5/2.4/3", "arugula": "25/2.6/3.7/0.7/1.6/2.1/27",
    "quinoa": "120/4.4/22/1.9/2.8/0.9/7", "sweet potato": "86/1.6/20/0.1/3/4.2/54",
    "pumpkin seeds": "559/30.23/10.71/49.05/6/1.4/7", "greek yogurt": "59/10/3.6/0.4/0/3.6/36",
    "granola": "489/13.7/53.9/24.3/8.9/19.8/26", "strawberries": "32/0.7/8/0.3/2/4.9/1",
    "honey": "304/0.3/82/0/0.2/82/4", "almonds": "579/21.15/21.55/49.93/12.5/4.35/1",
}
KEYS = ("calories", "protein", "carbs", "fat", "fiber", "sugar", "sodium")


def live(name):
    return {"nutrition_per_100g": dict(zip(KEYS, map(float, LIVE[name].split("/"))))} if name in LIVE else None


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(nutrition_facts_repository, "get_nutrition_facts_exact", live)
    menus._FACTS.clear()
    monkeypatch.setitem(appmod._HOME_CARD, "card", None)
    monkeypatch.setitem(appmod.app.config, "WTF_CSRF_ENABLED", False)
    return appmod.app.test_client()


def test_homepage_is_for_restaurants(client):
    html = client.get("/").get_data(as_text=True)
    assert "<title>Calories and Protein for Your Restaurant Menu | PureFyul</title>" in html
    assert html.count("<h1") == 1 and "Get a free sample" in html and "$49" in html
    for gone in ("Meal planner", "Skin Glow", "$7.99", "adsbygoogle"):
        assert gone not in html
    assert "halal" not in html.lower()
    for tag in re.findall(r"<script(?![^>]*\bsrc=)[^>]*>", html):
        assert "nonce=" in tag, tag


def test_homepage_qr_code_is_real_and_the_page_is_complete_without_scripts(client):
    html = client.get("/").get_data(as_text=True)
    rows = json.loads(re.search(r'id="scan-qr"[^>]*>(.*?)</script>', html, re.S).group(1))
    assert rows == menus.qr_rows("https://purefyul.com/example-menu") and len(rows) == len(rows[0])
    assert "513" in html and "45 g" in html and "made-up Sample Café" in html      # the dish, in plain text
    assert ">$0</b>" in html and "Then $49 a month, only if you keep it" in html


def test_homepage_faq_data_matches_what_is_shown(client):
    html = client.get("/").get_data(as_text=True)
    blocks = [json.loads(b) for b in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S)]
    names = [q["name"] for b in blocks if isinstance(b, dict) and b.get("@type") == "FAQPage" for q in b["mainEntity"]]
    assert names and all(f"<summary>{n}</summary>" in html.replace("&#39;", "'") for n in names)


def test_homepage_dish_uses_the_real_numbers_and_survives_a_database_error():
    menus._FACTS.clear()
    ok = menus.home_card(live)
    assert {k: ok["totals"][k] for k in ("calories", "protein", "fiber")} == menus.HOME_FALLBACK["totals"]
    assert ok["made_with"] == menus.HOME_FALLBACK["made_with"]
    assert [{k: x[k] for k in ("name", "calories", "protein", "fiber")} for x in ok["extras"]] == menus.HOME_FALLBACK["extras"]

    def broken(_name):
        raise RuntimeError("database is down")
    menus._FACTS.clear()
    assert menus.home_card(broken) == menus.HOME_FALLBACK
    menus._FACTS.clear()


def test_example_menu_is_public_and_says_it_is_made_up(client):
    r = client.get("/example-menu")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "X-Robots-Tag" not in r.headers
    assert "Sample Café and its recipes are made up" in html and "Avocado Egg Toast" in html


def test_private_demos_stay_private(client):
    r = client.get("/demo/clean-eatz")
    assert r.headers["X-Robots-Tag"] == "noindex, nofollow" and "Do your guests ask about this?" in r.get_data(as_text=True)
    assert client.get("/demo/example").status_code == 404


def _send(client, monkeypatch, **data):
    saved = {}

    class Cursor:
        lastrowid = 7

        def execute(self, _q, params=()):
            saved["row"] = params

        def close(self):
            pass

    class Conn:
        def cursor(self): return Cursor()
        def commit(self): pass
        def close(self): pass
    monkeypatch.setattr(db, "get_conn", lambda: Conn())
    monkeypatch.setattr(appmod, "send_admin_alert", lambda **k: saved.update(alert=k) or "ok")
    monkeypatch.setenv("CONTACT_NOTIFICATIONS_ENABLED", "0")
    r = client.post("/contact", data={"subject": "business", "name": "Ana", "email": "ana@cafe.com", **data})
    return r, saved


def test_menu_form_reaches_the_owner_with_the_restaurant_and_link(client, monkeypatch):
    r, saved = _send(client, monkeypatch, shop="Ana's Café", menu_link="anascafe.com/menu", message="")
    assert r.status_code == 303 and r.headers["Location"].endswith("/sample-requested")
    page = client.get("/sample-requested")
    assert "We got" in page.get_data(as_text=True) and page.headers["X-Robots-Tag"] == "noindex, nofollow"
    assert saved["alert"]["message"] == "Restaurant: Ana's Café\nMenu: anascafe.com/menu"
    assert saved["row"][2] == "business"


def test_the_form_asks_only_three_things(client):
    form = client.get("/").get_data(as_text=True).split('class="b-form"')[1].split("</form>")[0]
    assert re.findall(r'<input id="[^"]+"[^>]* name="(\w+)" required', form) == ["shop", "menu_link", "email"]


def test_no_name_needed_and_a_bad_email_goes_back_to_the_form(client, monkeypatch):
    r, saved = _send(client, monkeypatch, shop="Ana's Café", menu_link="x.com", name="")
    assert r.status_code == 303 and saved["alert"]["name"] == "Ana's Café"
    r, saved = _send(client, monkeypatch, shop="Ana's Café", menu_link="x.com", email="nope")
    assert r.headers["Location"].endswith("/#start") and "alert" not in saved


def test_the_automatic_email_talks_about_the_sample(monkeypatch):
    sent = {}
    monkeypatch.setattr(appmod, "send_hostinger_email", lambda **k: sent.update(k))
    appmod._send_contact_auto_ack("Ana's Café", "a@b.com", "business", "Restaurant: Ana's Café\nMenu: x", 3)
    assert "We got your menu" in sent["text_body"] and "reply if needed" not in sent["text_body"]
    appmod._send_contact_auto_ack("Ana", "a@b.com", "support", "Help", 4)
    assert "We received your message" in sent["text_body"]


def test_the_normal_contact_form_is_unchanged(client, monkeypatch):
    _r, saved = _send(client, monkeypatch, message="Hello, a question for you.")
    assert saved["alert"]["message"] == "Hello, a question for you."


def test_old_homepage_and_sitemap(client):
    assert client.get("/recipe-builder").status_code == 200
    xml = client.get("/sitemap.xml").get_data(as_text=True)
    assert "https://purefyul.com/example-menu<" in xml and "https://purefyul.com/recipe-builder<" in xml


if __name__ == "__main__":   # pages for screenshots
    import sys
    nutrition_facts_repository.get_nutrition_facts_exact = live
    appmod.app.run(port=int(sys.argv[1]))
