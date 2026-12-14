"""Add whey protein nutrition for the demo menus (protein shakes).

scripts/check_demo_ingredients.py on 2026-12-13 found "whey protein"
missing from the live database. Value per 100 g, from USDA FoodData
Central:
- Beverages, Protein powder whey based: FDC 173180 (SR Legacy)

This is a plain whey protein powder, the kind shops blend into shakes.
Flavoured powders differ a little; the demo pages say values are estimates.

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
    ('whey protein', 352.0, 78.1, 6.25, 1.56, 3.1, 0.0, 156.0, 100.0),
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

    print("PASS: Whey protein nutrition record committed locally.")


if __name__ == "__main__":
    main()
