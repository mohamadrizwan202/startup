"""Demo menus kept in the database (/demo/<slug>), made by the Growth Agent.

The hand-written demos in demo_menus.py stay as they are. These are the same
shape, but stored as rows so a new shop's demo needs no code change or deploy:

    {"business": "The Vegan Club", "place": "Cleveland, OH",
     "menu_source": "the menu on theveganclubcle.com",
     "items": [{"name": "...", "kind": "Bowl", "note": "...",
                "ingredients": [["chickpeas", 120], ["quinoa", 90]]}],
     "add_ons": ["hemp seeds", ...],          # optional
     "display_names": {"acai berry": "Açaí"}} # optional

A demo starts as a draft. A draft is shown only with its secret preview link
(/demo/<slug>?preview=<token>), so the owner can review it. Publishing makes
the plain /demo/<slug> address work. Ingredient names must match
nutrition_facts rows exactly (case-insensitive), the same rule as the
hand-written demos; anything else is refused, so a demo never shows a number
we can't back.
"""

from __future__ import annotations

import hmac
import json
import re
import secrets

import db
import demo_menus

SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{1,58}[a-z0-9])$")
MAX_ITEMS = 4
MIN_ITEMS = 2
MAX_INGREDIENTS = 12
MAX_GRAMS = 600
MAX_ADD_ONS = 16

_SQLITE_TABLE = """
    CREATE TABLE IF NOT EXISTS demo_pages (
        slug VARCHAR(64) PRIMARY KEY,
        business TEXT NOT NULL,
        data TEXT NOT NULL,
        status VARCHAR(12) NOT NULL DEFAULT 'draft',
        preview_token VARCHAR(48) NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        published_at TIMESTAMP,
        view_count INTEGER NOT NULL DEFAULT 0,
        last_viewed_at TIMESTAMP
    )
"""


class DemoError(ValueError):
    """The demo was refused. .problems lists why, in plain words."""

    def __init__(self, problems):
        super().__init__("; ".join(problems))
        self.problems = list(problems)


def _run(sql, params=(), fetch=False):
    conn = db.get_conn()
    try:
        cur = conn.cursor()
        if not db.USE_POSTGRES:
            cur.execute(_SQLITE_TABLE)  # Postgres gets it from migration 037
        cur.execute(db.prepare_query(sql), params)
        rows = [db.row_to_dict(r) for r in cur.fetchall()] if fetch else None
        conn.commit()
        return rows
    finally:
        conn.close()


def ingredient_names() -> list[str]:
    """Every ingredient name the nutrition data has."""
    conn = db.get_conn()
    try:
        cur = conn.cursor()
        cur.execute("SELECT ingredient FROM nutrition_facts ORDER BY ingredient")
        return [str(db.row_to_dict(r)["ingredient"]).strip() for r in cur.fetchall()]
    finally:
        conn.close()


def _text(value, limit):
    return re.sub(r"\s+", " ", str(value or "")).strip()[:limit]


def clean(payload, known_names) -> dict:
    """Check and tidy a demo from the API. Raises DemoError."""
    problems = []
    if not isinstance(payload, dict):
        raise DemoError(["The demo must be a JSON object."])
    known = {n.casefold(): n for n in known_names}

    business = _text(payload.get("business"), 120)
    if not business:
        problems.append("business is required.")

    items_in = payload.get("items")
    if not isinstance(items_in, list) or not MIN_ITEMS <= len(items_in) <= MAX_ITEMS:
        problems.append(f"items must be a list of {MIN_ITEMS} to {MAX_ITEMS} menu items.")
        items_in = items_in if isinstance(items_in, list) else []

    items = []
    for i, item in enumerate(items_in[:MAX_ITEMS], start=1):
        if not isinstance(item, dict):
            problems.append(f"item {i} must be an object.")
            continue
        name = _text(item.get("name"), 80)
        if not name:
            problems.append(f"item {i} needs a name.")
        ings_in = item.get("ingredients")
        if not isinstance(ings_in, list) or not 1 <= len(ings_in) <= MAX_INGREDIENTS:
            problems.append(f"{name or f'item {i}'}: needs 1 to {MAX_INGREDIENTS} ingredients.")
            ings_in = []
        ings = []
        for pair in ings_in:
            if not (isinstance(pair, (list, tuple)) and len(pair) == 2):
                problems.append(f"{name}: each ingredient must be [name, grams].")
                continue
            raw, grams = pair
            exact = known.get(str(raw or "").strip().casefold())
            if not exact:
                problems.append(f"{name}: '{_text(raw, 60)}' is not in our nutrition data.")
                continue
            try:
                grams = int(round(float(grams)))
            except (TypeError, ValueError):
                grams = 0
            if not 1 <= grams <= MAX_GRAMS:
                problems.append(f"{name}: {exact} must be 1 to {MAX_GRAMS} grams.")
                continue
            ings.append([exact, grams])
        items.append({"name": name, "kind": _text(item.get("kind"), 40) or "Menu item",
                      "note": _text(item.get("note"), 200), "ingredients": ings})

    add_ons = []
    for raw in (payload.get("add_ons") or [])[:MAX_ADD_ONS]:
        exact = known.get(str(raw or "").strip().casefold())
        if exact and exact not in add_ons:
            add_ons.append(exact)

    display_names = {}
    for key, shown in (payload.get("display_names") or {}).items():
        exact = known.get(str(key or "").strip().casefold())
        if exact and _text(shown, 40):
            display_names[exact] = _text(shown, 40)

    if problems:
        raise DemoError(problems)
    out = {"business": business, "place": _text(payload.get("place"), 80),
           "menu_source": _text(payload.get("menu_source"), 160) or f"the menu on {business}'s website",
           "items": items}
    if add_ons:
        out["add_ons"] = add_ons
    if display_names:
        out["display_names"] = display_names
    return out


def check_slug(slug) -> str:
    slug = str(slug or "").strip().lower()
    if not SLUG_RE.match(slug):
        raise DemoError(["The address must be 3 to 60 lowercase letters, numbers or dashes."])
    if demo_menus.get_demo(slug):
        raise DemoError(["That address is taken by a hand-made demo."])
    return slug


def save_draft(slug, payload, known_names=None) -> dict:
    """Create or replace a demo. A new demo is a draft; an edited one keeps its status."""
    slug = check_slug(slug)
    data = clean(payload, known_names if known_names is not None else ingredient_names())
    token = secrets.token_urlsafe(18)
    _run(
        "INSERT INTO demo_pages (slug, business, data, status, preview_token) VALUES (?, ?, ?, 'draft', ?) "
        "ON CONFLICT (slug) DO UPDATE SET business = excluded.business, data = excluded.data, "
        "updated_at = CURRENT_TIMESTAMP",
        (slug, data["business"], json.dumps(data, ensure_ascii=False), token),
    )
    return get_row(slug)


def get_row(slug):
    rows = _run("SELECT slug, business, data, status, preview_token FROM demo_pages WHERE slug = ?",
                (str(slug or "").strip().lower(),), fetch=True)
    return rows[0] if rows else None


def set_status(slug, status) -> dict | None:
    assert status in ("draft", "published")
    stamp = ", published_at = COALESCE(published_at, CURRENT_TIMESTAMP)" if status == "published" else ""
    _run(f"UPDATE demo_pages SET status = ?, updated_at = CURRENT_TIMESTAMP{stamp} WHERE slug = ?",
         (status, str(slug or "").strip().lower()))
    return get_row(slug)


def get_for_view(slug, preview=None):
    """The demo for /demo/<slug>: published, or a draft with the right preview token."""
    try:
        row = get_row(slug)
    except Exception:
        return None
    if not row:
        return None
    is_preview = bool(preview) and hmac.compare_digest(str(preview), str(row["preview_token"]))
    if row["status"] != "published" and not is_preview:
        return None
    demo = json.loads(row["data"])
    demo["story"] = True            # the page plays its built-in story video
    demo["is_draft"] = row["status"] != "published"
    demo["can_download"] = is_preview  # only the owner's preview link offers the video download
    return demo


# ------------------------------------------------------------------ numbers for the emails

def dish_numbers(slug) -> list[dict]:
    """[{"name", "calories", "protein"}] for a demo: the same totals its page shows. A dish with an
    ingredient missing from the data, or a part "not counted" in its note, is left out."""
    from nutrition_facts_repository import get_nutrition_facts_exact
    row = get_row(slug)
    out = []
    for item in (json.loads(row["data"]).get("items") or []) if row else []:
        if re.search(r"not (?:counted|included)|left out|without", item.get("note") or "", re.I):
            continue
        calories = protein = 0.0
        for name, grams in item["ingredients"]:
            n = (get_nutrition_facts_exact(name) or {}).get("nutrition_per_100g") or {}
            if n.get("calories") is None or n.get("protein") is None:
                break
            calories += float(n["calories"]) * grams / 100
            protein += float(n["protein"]) * grams / 100
        else:
            out.append({"name": item["name"], "calories": round(calories), "protein": round(protein)})
    return out


# ------------------------------------------------------------------ opens

# Link previews, email-security scanners and tools fetch links without a person.
_NOT_A_PERSON = re.compile(
    r"bot|crawl|spider|slurp|preview|facebookexternalhit|whatsapp|skype|linkedin|embedly|"
    r"pinterest|vkshare|w3c|curl|wget|python|requests|headless|lighthouse|inspection|"
    r"proofpoint|mimecast|barracuda|safelinks|scanner|monitor|uptime", re.I)


def record_view(slug, user_agent="", method="GET") -> bool:
    """Count one real visit to a published demo. Never breaks the page."""
    if method != "GET" or not user_agent or _NOT_A_PERSON.search(user_agent):
        return False
    try:
        _run("UPDATE demo_pages SET view_count = view_count + 1, last_viewed_at = CURRENT_TIMESTAMP "
             "WHERE slug = ? AND status = 'published'", (str(slug or "").strip().lower(),))
        return True
    except Exception:  # e.g. migration 038 not run yet
        return False


def views(slugs) -> dict:
    """{slug: {"views": n, "last_viewed_at": iso}} for the given slugs. {} if unavailable."""
    slugs = [str(x).strip().lower() for x in slugs if SLUG_RE.match(str(x).strip().lower())][:200]
    if not slugs:
        return {}
    marks = ", ".join("?" for _ in slugs)
    try:
        rows = _run(f"SELECT slug, view_count, last_viewed_at FROM demo_pages WHERE slug IN ({marks})",
                    tuple(slugs), fetch=True)
    except Exception:
        return {}
    out = {}
    for r in rows:
        last = r["last_viewed_at"]
        out[r["slug"]] = {"views": int(r["view_count"] or 0),
                          "last_viewed_at": last.isoformat() if hasattr(last, "isoformat") else last}
    return out
