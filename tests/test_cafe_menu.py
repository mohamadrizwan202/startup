"""Live café menu pages: numbers, the QR card and the open counter."""
import json
import re

from test_business_home import LIVE, appmod, client, live  # noqa: F401  (client is a fixture)

import menus

PHONE = {"User-Agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X)"}


def data(html):
    return json.loads(re.search(r'<script id="menu-data"[^>]*>(.*?)</script>', html, re.S).group(1))


def test_every_menu_is_complete_and_its_choices_make_sense():
    for slug, menu in menus.MENUS.items():
        assert re.fullmatch(r"[a-z0-9-]{3,60}", slug)
        assert re.fullmatch(r"#[0-9A-Fa-f]{6}", menu["color"])
        for section in menu["sections"]:
            for item in section["items"]:
                names = [n for n, _g in item["ingredients"]]
                assert set(item.get("leave_out") or ()) <= set(names), item["name"]
                assert all(0 < g <= 600 for _n, g in item["ingredients"] + list(item.get("extras") or ()))
    assert all(n in LIVE for n in menus.ingredient_names(menus.MENUS[menus.EXAMPLE_SLUG]))


def test_customer_page_shows_the_items_and_no_sales_text(client):
    r = client.get("/menu/sample-cafe")
    html = r.get_data(as_text=True)
    assert r.status_code == 200 and "<h1>Sample Café</h1>" in html
    wrap = next(i for s in data(html) for i in s["items"] if i["name"] == "Grilled Chicken Wrap")
    assert round(wrap["totals"]["calories"]) == 513 and round(wrap["totals"]["protein"]) == 45
    assert [x["name"] for x in wrap["extras"]] == ["Avocado", "Extra grilled chicken", "Egg"]
    assert "Have an allergy? Tell the staff." in html and "Nothing has been sent from your phone" in html
    for gone in ("Prepared for", "$49", "Get a free sample", "clarity", "googlesyndication"):
        assert gone not in html
    assert all("nonce=" in t for t in re.findall(r"<script[^>]*>", html))
    assert client.get("/menu/no-such-cafe").status_code == 404
    assert client.get("/menu/no-such-cafe/card").status_code == 404


def test_an_item_with_a_missing_ingredient_shows_no_numbers():
    menus._FACTS.clear()
    menu = {"sections": [{"name": "A", "items": [
        {"name": "Wrap", "ingredients": [("egg", 50), ("dragon sauce", 20)], "leave_out": ["egg"], "extras": [("avocado", 50)]}]}]}
    item = menus.page_data(menu, live)[0]["items"][0]
    assert item["totals"] is None and item["leave_out"] == [] and item["extras"] == []


def test_a_database_error_is_not_remembered():
    menus._FACTS.clear()

    def down(_n):
        raise RuntimeError("down")
    assert menus._per100("egg", down) is None
    assert menus._per100("egg", live)["calories"] == 155
    menus._FACTS.clear()


def test_a_draft_says_so_and_is_not_counted(client, monkeypatch):
    monkeypatch.setitem(menus.MENUS, "blue-door", dict(menus.MENUS["sample-cafe"], business="Blue Door", is_draft=True, is_example=False))
    monkeypatch.setattr(menus, "record_open", lambda *a: 1 / 0)
    r = client.get("/menu/blue-door")
    assert "Draft for Blue Door" in r.get_data(as_text=True) and r.headers["X-Robots-Tag"] == "noindex"


def test_qr_card_points_at_the_live_menu(client, monkeypatch):
    seen = []
    real = menus.qr_svg
    monkeypatch.setattr(menus, "qr_svg", lambda url: seen.append(url) or real(url))
    html = client.get("/menu/sample-cafe/card").get_data(as_text=True)
    assert seen == ["https://purefyul.com/menu/sample-cafe?from=qr"]
    assert html.count("Scan for calories") == 4 and html.count("<svg") == 4


def test_opens_are_counted_by_source_without_bots(client):
    before = (menus.opens() or {}).get("sample-cafe", {"qr_week": 0, "link_week": 0, "all": 0})
    client.get("/menu/sample-cafe?from=qr", headers=PHONE)
    client.get("/menu/SAMPLE-CAFE?from=qr", headers=PHONE)
    client.get("/menu/sample-cafe", headers=PHONE)
    client.get("/menu/sample-cafe", headers={"User-Agent": "Googlebot/2.1"})
    after = menus.opens()["sample-cafe"]
    assert (after["qr_week"] - before["qr_week"], after["link_week"] - before["link_week"], after["all"] - before["all"]) == (2, 1, 3)


def test_the_page_works_when_the_counter_is_broken(client, monkeypatch):
    def broken(*a, **k):
        raise RuntimeError("no table")
    monkeypatch.setattr(menus, "_run", broken)
    assert client.get("/menu/sample-cafe?from=qr", headers=PHONE).status_code == 200
    assert menus.opens() is None


def test_admin_list_is_private(client):
    assert client.get("/admin/menus").status_code == 403
    with client.session_transaction() as s:
        s["is_admin"] = True
    html = client.get("/admin/menus").get_data(as_text=True)
    assert "Sample Café" in html and "/menu/sample-cafe/card" in html
