"""Add nutrition for the no-cook Layer A recipes (salad jars and wraps).

The live database had 52 of the 59 Layer A ingredients (checked with
scripts/check_layer_a_ingredients.py on 2026-12-13). These are the 7 missing,
per 100 g, from USDA FoodData Central:
- Chickpeas, mature seeds, canned, drained, rinsed in tap water: FDC 173801
- Beans, black, canned, sodium added, drained and rinsed: FDC 2644285
  (Foundation; it reports no fiber or sugar, so those two come from
  Beans, black, mature seeds, canned, low sodium: FDC 175238)
- Beans, kidney, red, mature seeds, canned, drained solids: FDC 174285
  (per-can values, 266 g, scaled to 100 g)
- Fish, tuna, light, canned in water, drained solids: FDC 334194
  (Foundation)
- Cheese, feta: FDC 173420
- Hummus, commercial: FDC 174289 (sodium scaled from the 15 g tablespoon)
- Tortillas, ready-to-bake or -fry, whole wheat: FDC 174081 (per-tortilla
  values, 41 g, scaled to 100 g)

Canned beans and tuna are drained, as the recipes use them. Lookup names
start with "canned" so they never collide with dry or cooked forms.

The legacy sodium_g column stores milligrams.

Safety:
- Local PostgreSQL only.
- Requires explicit --apply-local.
- Inserts only; never updates existing records.
- Rejects existing or duplicate nutrition identities.
- Verifies inserted values before commit.
"""

from __future__ import annotations

import math
import sys
from urllib.parse import parse_qsl, urlsplit

ROWS = (
    ('canned chickpeas', 138.0, 7.0, 22.9, 2.5, 6.3, 4.0, 212.0, 100.0),
    ('canned black beans', 118.0, 6.9, 19.8, 1.3, 6.9, 0.23, 218.0, 100.0),
    ('canned kidney beans', 124.0, 8.0, 21.5, 1.05, 5.5, 3.8, 231.0, 100.0),
    ('canned tuna', 90.0, 19.0, 0.0, 0.94, 0.0, 0.0, 220.0, 100.0),
    ('feta cheese', 264.0, 14.21, 4.09, 21.28, 0.0, 4.09, 917.0, 100.0),
    ('hummus', 237.0, 7.8, 15.0, 17.8, 5.5, 0.6, 426.0, 100.0),
    ('whole wheat tortilla', 310.0, 9.8, 45.9, 9.8, 9.8, 2.4, 617.0, 100.0),
)
COLUMNS = (
    "ingredient", "calories", "protein_g", "carbs_g",
    "fat_g", "fiber_g", "sugar_g", "sodium_g",
    "serving_size_g",
)


def main():
    if sys.argv[1:] != ["--apply-local"]:
        raise SystemExit("No changes made. Explicit --apply-local required.")

    from dotenv import dotenv_values
    import psycopg

    url = dotenv_values(".env.local").get("DATABASE_URL") or ""
    target = urlsplit(url)

    if not (
        target.scheme in ("postgres", "postgresql")
        and target.hostname == "127.0.0.1"
        and target.port == 5432
        and target.path == "/purefyul"
        and all(k == "sslmode" for k, _ in parse_qsl(target.query))
    ):
        raise SystemExit("STOP: Only local purefyul PostgreSQL permitted.")

    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT current_database(),
                       host(inet_server_addr()),
                       inet_server_port()
            """)
            identity = cur.fetchone()

            if identity != ("purefyul", "127.0.0.1", 5432):
                raise RuntimeError("Unexpected PostgreSQL server identity.")

            for row in ROWS:
                cur.execute("""
                    SELECT COUNT(*)
                    FROM public.nutrition_facts
                    WHERE LOWER(BTRIM(ingredient)) = %s
                """, (row[0],))

                if cur.fetchone()[0] != 0:
                    raise RuntimeError(
                        f"{row[0]}: nutrition record already exists"
                    )

            column_sql = ", ".join(COLUMNS)
            placeholders = ", ".join(["%s"] * len(COLUMNS))

            for row in ROWS:
                cur.execute(
                    f"INSERT INTO public.nutrition_facts "
                    f"({column_sql}) VALUES ({placeholders})",
                    row,
                )

            for expected in ROWS:
                cur.execute(f"""
                    SELECT {column_sql}
                    FROM public.nutrition_facts
                    WHERE LOWER(BTRIM(ingredient)) = %s
                """, (expected[0],))

                actual = cur.fetchall()

                if len(actual) != 1:
                    raise RuntimeError(
                        f"{expected[0]}: expected one nutrition record"
                    )

                for value, reference in zip(actual[0], expected):
                    if isinstance(reference, str):
                        if value != reference:
                            raise RuntimeError("Ingredient identity mismatch")
                    elif not math.isclose(
                        float(value), reference,
                        rel_tol=0, abs_tol=0.00001
                    ):
                        raise RuntimeError(
                            f"{expected[0]}: nutrition verification failed"
                        )

    print("PASS: Seven Layer A nutrition records committed locally.")


if __name__ == "__main__":
    main()
