"""Read-only check: which Layer A ingredients exist in the nutrition database.

Run once against the live database before launching chia pudding, smoothie
bowls, salad jars and wraps:

    DATABASE_URL="postgresql://..." python3 scripts/check_layer_a_ingredients.py

It only runs SELECT queries and changes nothing. For each ingredient it
prints FOUND with the stored per-100 g values, or MISSING. Check that FOUND
values match the form the recipes use (for example canned and drained beans
are about 90-140 kcal per 100 g; dry beans are about 340). Missing ones need
a nutrition migration before launch.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import layer_a_presets  # noqa: E402

COLUMNS = (
    "calories", "protein_g", "carbs_g", "fat_g",
    "fiber_g", "sugar_g", "sodium_g",
)


def ingredient_names() -> list[str]:
    names = set()
    for table in (layer_a_presets.PUBLIC, layer_a_presets.ACCOUNT):
        for recipes in table.values():
            for _name, items in recipes.values():
                names.update(lookup for lookup, _grams in items)
    return sorted(names)


def main() -> int:
    url = os.environ.get("DATABASE_URL") or ""
    if not url.startswith(("postgres://", "postgresql://")):
        print("Set DATABASE_URL to the Postgres database to check.")
        return 2

    import psycopg

    names = ingredient_names()
    missing = []
    with psycopg.connect(url) as conn:
        conn.read_only = True
        with conn.cursor() as cur:
            for name in names:
                cur.execute(
                    "SELECT ingredient, " + ", ".join(COLUMNS)
                    + " FROM nutrition_facts"
                    " WHERE LOWER(BTRIM(ingredient)) = LOWER(BTRIM(%s))",
                    (name,),
                )
                rows = cur.fetchall()
                if not rows:
                    missing.append(name)
                    print(f"MISSING  {name}")
                elif len(rows) > 1:
                    print(f"DUPLICATE {name}: {len(rows)} rows (fix before launch)")
                else:
                    values = ", ".join(
                        f"{col}={val}" for col, val in zip(COLUMNS, rows[0][1:])
                    )
                    print(f"FOUND    {name}: {values}")

    print()
    print(f"{len(names) - len(missing)} found, {len(missing)} missing.")
    if missing:
        print("Missing:", ", ".join(missing))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
