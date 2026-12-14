"""Read-only: find nutrition_facts rows whose name contains a word.

Use it when a demo ingredient shows as MISSING, to see if it exists
under another name.

  python scripts/find_ingredient_names.py acai whey protein
It asks for the database URL (hidden input, nothing is saved).
"""

from __future__ import annotations

import getpass
import sys

import psycopg


def main() -> None:
    words = [w.strip().lower() for w in sys.argv[1:] if w.strip()]
    if not words:
        raise SystemExit("Give one or more words to search for, e.g.: acai whey")
    url = getpass.getpass("Database URL (hidden): ").strip()
    if not url.startswith(("postgres://", "postgresql://")):
        raise SystemExit("STOP: that does not look like a PostgreSQL URL.")

    with psycopg.connect(url) as conn, conn.cursor() as cur:
        for word in words:
            cur.execute(
                "SELECT ingredient, calories, protein_g FROM nutrition_facts "
                "WHERE LOWER(ingredient) LIKE %s ORDER BY ingredient LIMIT 25",
                (f"%{word}%",),
            )
            rows = cur.fetchall()
            print(f"\n'{word}': {len(rows)} match(es)")
            for name, kcal, protein in rows:
                print(f"  {name:32} {kcal:>6} kcal  {protein:>5} g protein per 100 g")


if __name__ == "__main__":
    main()
