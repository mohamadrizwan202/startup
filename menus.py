"""Live café menus: what customers see after scanning the QR code (/menu/<slug>).

One entry per café, built from the café's own recipes:

    "blue-door": {
        "business": "Blue Door Café", "place": "Salt Lake City",
        "color": "#1D6B46",                      # the café's color (dark enough for white text)
        "display_names": {"egg": "Fried egg"},   # optional
        "sections": [{"name": "Breakfast", "items": [{
            "name": "Egg Toast", "note": "On sourdough",
            "ingredients": [("bread", 90), ("egg", 100)],   # name in our nutrition data, grams
            "leave_out": ["egg"],                           # what the kitchen can leave out
            "extras": [("avocado", 50)],                    # what the kitchen can add, and how much
        }]}],
    }

The café decides leave_out and extras. An item shows numbers only when every ingredient is in
the nutrition data: a total with something missing would be wrong, so it says "Ask the staff".
Run `python menus.py` to list ingredients that aren't in the data yet.
"""

from __future__ import annotations

import re
import time

import db
from demo_menus import DISPLAY_NAMES

KEYS = ("calories", "protein", "carbs", "fat", "fiber", "sugar", "sodium")
EXAMPLE_SLUG = "sample-cafe"

MENUS = {
    EXAMPLE_SLUG: {  # made up; also shown at /example-menu
        "business": "Sample Café",
        "place": "A made-up café",
        "is_example": True,
        "color": "#1D6B46",
        "display_names": {"bread": "Toasted bread", "egg": "Egg", "chicken breast": "Grilled chicken",
                          "whole wheat tortilla": "Wheat tortilla"},
        "sections": [
            {"name": "Breakfast", "items": [
                {"name": "Avocado Egg Toast", "note": "Two slices",
                 "ingredients": [("bread", 90), ("avocado", 70), ("egg", 100), ("cherry tomatoes", 40), ("olive oil", 5)],
                 "leave_out": ["egg", "cherry tomatoes"], "extras": [("hummus", 30), ("spinach", 20)]},
                {"name": "Yogurt Granola Cup", "note": "",
                 "ingredients": [("greek yogurt", 200), ("granola", 40), ("strawberries", 60), ("honey", 10)],
                 "leave_out": ["granola", "honey"], "extras": [("almonds", 15), ("strawberries", 40)]},
            ]},
            {"name": "Wraps and sandwiches", "items": [
                {"name": "Grilled Chicken Wrap", "note": "",
                 "ingredients": [("whole wheat tortilla", 70), ("chicken breast", 110), ("hummus", 40),
                                 ("spinach", 25), ("tomatoes", 40), ("cucumber", 40)],
                 "leave_out": ["hummus", "tomatoes", "cucumber"],
                 "extras": [("avocado", 50), ("chicken breast", 60), ("egg", 50)]},
                {"name": "Grilled Chicken Sandwich", "note": "",   # the one on the homepage
                 "ingredients": [("bread", 100), ("romaine lettuce", 20), ("tomatoes", 50), ("chicken breast", 100)],
                 "leave_out": ["romaine lettuce", "tomatoes"], "extras": [("avocado", 50), ("hummus", 30)]},
                {"name": "Hummus Veggie Sandwich", "note": "",
                 "ingredients": [("bread", 100), ("hummus", 60), ("cucumber", 50), ("bell peppers", 40),
                                 ("tomatoes", 50), ("arugula", 15)],
                 "leave_out": ["bell peppers", "tomatoes", "arugula"], "extras": [("avocado", 50), ("egg", 50)]},
            ]},
            {"name": "Bowls and plates", "items": [
                {"name": "Chicken Rice Plate", "note": "",
                 "ingredients": [("brown rice", 180), ("chicken breast", 140), ("broccoli", 120), ("olive oil", 8)],
                 "leave_out": ["broccoli", "olive oil"], "extras": [("avocado", 50), ("chicken breast", 60)]},
                {"name": "Sweet Potato Quinoa Bowl", "note": "",
                 "ingredients": [("quinoa", 150), ("sweet potato", 120), ("avocado", 50), ("spinach", 30),
                                 ("pumpkin seeds", 15), ("olive oil", 8)],
                 "leave_out": ["pumpkin seeds", "avocado"], "extras": [("chicken breast", 80), ("egg", 50)]},
            ]},
        ],
    },
}


def get_menu(slug):
    return MENUS.get(str(slug or "").strip().lower())


def show_name(name, menu):
    return (menu.get("display_names") or {}).get(name) or DISPLAY_NAMES.get(name) or name[:1].upper() + name[1:]


def ingredient_names(menu):
    out = []
    for s in menu["sections"]:
        for i in s["items"]:
            for name, _g in list(i["ingredients"]) + list(i.get("extras") or ()):
                if name not in out:
                    out.append(name)
    return out


# ------------------------------------------------------------------ numbers

_FACTS: dict[str, tuple[float, dict]] = {}
FACTS_SECONDS = 3600


def _per100(name, lookup):
    """{calories, protein, ...} per 100 g, or None. Kept for an hour; failures are not kept."""
    hit = _FACTS.get(name)
    if hit and time.time() - hit[0] < FACTS_SECONDS:
        return hit[1]
    try:
        n = (lookup(name) or {}).get("nutrition_per_100g") or {}
    except Exception:
        return hit[1] if hit else None
    if n.get("calories") is None:
        return None
    facts = {k: float(n.get(k) or 0) for k in KEYS}
    _FACTS[name] = (time.time(), facts)
    return facts


def _amount(name, grams, lookup):
    f = _per100(name, lookup)
    return {k: round(f[k] * grams / 100, 2) for k in KEYS} if f else None


def page_data(menu, lookup) -> list[dict]:
    """Sections and items ready for the page, with numbers where we have all of them."""
    sections, n = [], 0
    for s in menu["sections"]:
        items = []
        for i in s["items"]:
            parts = [(name, _amount(name, g, lookup)) for name, g in i["ingredients"]]
            whole = all(p for _n, p in parts)
            leave = [{"name": show_name(name, menu), **p} for name, p in parts
                     if whole and name in (i.get("leave_out") or ())]
            extras = []
            for name, g in i.get("extras") or ():
                p = _amount(name, g, lookup)
                if whole and p:
                    again = any(name == x for x, _g in i["ingredients"])
                    label = show_name(name, menu)
                    extras.append({"name": f"Extra {label[0].lower() + label[1:]}" if again else label, **p})
            items.append({
                "id": n, "name": i["name"], "note": i.get("note") or "",
                "made_with": ", ".join(show_name(x, menu) for x, _g in i["ingredients"]).capitalize(),
                "totals": {k: round(sum(p[k] for _n, p in parts), 2) for k in KEYS} if whole else None,
                "leave_out": leave, "extras": extras,
            })
            n += 1
        sections.append({"name": s["name"], "items": items})
    return sections


# The homepage sandwich if the database can't be read: the live values on Dec 31, 2026.
HOME_FALLBACK = {
    "name": "Grilled Chicken Sandwich", "calories": 442, "protein": 41,
    "layers": [{"name": "Lettuce", "calories": 3, "protein": 0}, {"name": "Tomato", "calories": 9, "protein": 0},
               {"name": "Grilled chicken", "calories": 165, "protein": 31}, {"name": "Bread", "calories": 265, "protein": 9}],
}


def home_sandwich(lookup) -> dict:
    """The sandwich that opens on the homepage: its total and each layer, from top to bottom."""
    menu = MENUS[EXAMPLE_SLUG]
    item = next(i for s in menu["sections"] for i in s["items"] if i["name"] == HOME_FALLBACK["name"])
    parts = {name: _amount(name, g, lookup) for name, g in item["ingredients"]}
    if not all(parts.values()):
        return HOME_FALLBACK
    labels = {"romaine lettuce": "Lettuce", "tomatoes": "Tomato", "chicken breast": "Grilled chicken", "bread": "Bread"}
    return {"name": item["name"],
            "calories": round(sum(p["calories"] for p in parts.values())), "protein": round(sum(p["protein"] for p in parts.values())),
            "layers": [{"name": label, "calories": round(parts[k]["calories"]), "protein": round(parts[k]["protein"])}
                       for k, label in labels.items()]}


# ------------------------------------------------------------------ QR code

def qr_rows(url: str) -> list[str]:
    """The QR code as rows of "1" (dark) and "0" (light), without the quiet border."""
    from reportlab.graphics.barcode import qrencoder
    code = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    code.addData(url)
    code.make()
    n = code.getModuleCount()
    return ["".join("1" if code.isDark(r, c) else "0" for c in range(n)) for r in range(n)]


def qr_svg(url: str) -> str:
    """The QR code as an SVG (black on white, with the quiet border scanners need)."""
    rows = qr_rows(url)
    size, border = len(rows), 4
    path = "".join(f"M{c + border} {r + border}h1v1h-1z" for r in range(size) for c in range(size) if rows[r][c] == "1")
    full = size + 2 * border
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {full} {full}" shape-rendering="crispEdges" '
            f'role="img" aria-label="QR code"><path fill="#fff" d="M0 0h{full}v{full}H0z"/><path fill="#000" d="{path}"/></svg>')


# ------------------------------------------------------------------ how often a menu is opened

_NOT_A_PERSON = re.compile(r"bot|crawl|spider|preview|facebookexternalhit|whatsapp|curl|wget|python|headless|monitor", re.I)


def _run(sql, params=(), fetch=False):
    conn = db.get_conn()
    try:
        cur = conn.cursor()
        if not db.USE_POSTGRES:  # Postgres gets it from migration 039
            cur.execute("CREATE TABLE IF NOT EXISTS menu_opens (slug TEXT, day TEXT DEFAULT CURRENT_DATE, "
                        "source TEXT, opens INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (slug, day, source))")
        cur.execute(db.prepare_query(sql), params)
        rows = [db.row_to_dict(r) for r in cur.fetchall()] if fetch else None
        conn.commit()
        return rows
    finally:
        conn.close()


def record_open(slug, source, user_agent="") -> bool:
    """Add one to today's count. No name, address or device is saved. Never breaks the page."""
    if not user_agent or _NOT_A_PERSON.search(user_agent):
        return False
    try:
        _run("INSERT INTO menu_opens (slug, day, source, opens) VALUES (?, CURRENT_DATE, ?, 1) "
             "ON CONFLICT (slug, day, source) DO UPDATE SET opens = menu_opens.opens + 1",
             (slug, "qr" if source == "qr" else "link"))
        return True
    except Exception:  # e.g. migration 039 not run yet
        return False


def opens() -> dict | None:
    """{slug: {"qr_week", "link_week", "all"}}, or None if the counter isn't set up."""
    since = "CURRENT_DATE - 6" if db.USE_POSTGRES else "date('now', '-6 day')"
    try:
        rows = _run(f"SELECT slug, SUM(CASE WHEN source='qr' AND day >= {since} THEN opens ELSE 0 END) AS qr_week, "
                    f"SUM(CASE WHEN source='link' AND day >= {since} THEN opens ELSE 0 END) AS link_week, "
                    "SUM(opens) AS total FROM menu_opens GROUP BY slug", fetch=True)
    except Exception:
        return None
    return {r["slug"]: {"qr_week": int(r["qr_week"]), "link_week": int(r["link_week"]), "all": int(r["total"])} for r in rows}


if __name__ == "__main__":
    from nutrition_facts_repository import get_nutrition_facts_exact
    for _slug, _menu in MENUS.items():
        _bad = [x for x in ingredient_names(_menu) if not _per100(x, get_nutrition_facts_exact)]
        print(_slug, "OK" if not _bad else "NOT IN THE DATA: " + ", ".join(_bad))
