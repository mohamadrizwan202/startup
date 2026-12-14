"""Add the 7 Layer A nutrition rows to the production database.

Same rows as migrations/034_add_layer_a_nutrition.py (values and USDA
sources are listed there). Safe to run more than once:
- only inserts ingredients that are missing, never changes existing rows
- shows the database host and asks for "yes" before writing
- checks all 7 rows are present before it commits

Run from the repo folder:
  python scripts/add_layer_a_nutrition_prod.py
It asks for the database URL (input is hidden). Use the External Database
URL from Render; nothing is saved.
"""

from __future__ import annotations

import getpass
import importlib.util
from pathlib import Path
from urllib.parse import urlsplit

import psycopg

_MIGRATION = Path(__file__).resolve().parent.parent / "migrations" / "034_add_layer_a_nutrition.py"
_spec = importlib.util.spec_from_file_location("layer_a_nutrition_034", _MIGRATION)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
ROWS = _module.ROWS


def main() -> None:
    url = getpass.getpass("Production database URL (hidden): ").strip()
    target = urlsplit(url)
    if target.scheme not in ("postgres", "postgresql") or not target.hostname:
        raise SystemExit("STOP: that does not look like a PostgreSQL URL. Nothing changed.")

    print(f"Database host: {target.hostname}   database: {target.path.lstrip('/')}")
    if input('Type "yes" to add the missing Layer A ingredients: ').strip() != "yes":
        raise SystemExit("Cancelled. Nothing changed.")

    names = [row[0] for row in ROWS]
    with psycopg.connect(url) as conn:
        with conn.cursor() as cur:
            added = []
            for row in ROWS:
                cur.execute(
                    "SELECT COUNT(*) FROM public.nutrition_facts "
                    "WHERE LOWER(BTRIM(ingredient)) = %s",
                    (row[0],),
                )
                if cur.fetchone()[0]:
                    continue
                cur.execute(
                    "INSERT INTO public.nutrition_facts "
                    "(ingredient, calories, protein_g, carbs_g, fat_g, "
                    "fiber_g, sugar_g, sodium_g, serving_size_g) "
                    "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)",
                    row,
                )
                added.append(row[0])

            cur.execute(
                "SELECT COUNT(DISTINCT LOWER(BTRIM(ingredient))) "
                "FROM public.nutrition_facts "
                "WHERE LOWER(BTRIM(ingredient)) = ANY(%s)",
                (names,),
            )
            present = cur.fetchone()[0]
            if present != len(ROWS):
                conn.rollback()
                raise SystemExit(f"STOP: only {present} of {len(ROWS)} found. Nothing changed.")
        conn.commit()

    print(f"PASS: {len(ROWS)} of {len(ROWS)} Layer A ingredients are in the database "
          f"({len(added)} added now: {', '.join(added) or 'none'}).")


if __name__ == "__main__":
    main()
