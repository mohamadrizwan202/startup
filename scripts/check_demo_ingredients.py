"""Read-only check: are the demo menu ingredients in the nutrition database?

Prints each ingredient with its calories per 100 g (to spot raw vs cooked
values) and lists the missing ones. Changes nothing.

  python scripts/check_demo_ingredients.py
It asks for the database URL (hidden input, nothing is saved).
"""

from __future__ import annotations

import getpass
import sys
from pathlib import Path

import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import demo_menus  # noqa: E402


def main() -> None:
    url = getpass.getpass("Database URL (hidden): ").strip()
    if not url.startswith(("postgres://", "postgresql://")):
        raise SystemExit("STOP: that does not look like a PostgreSQL URL.")

    names = []
    for demo in demo_menus.DEMOS.values():
        for name in demo_menus.all_lookup_names(demo):
            if name not in names:
                names.append(name)

    missing = []
    with psycopg.connect(url) as conn, conn.cursor() as cur:
        for name in names:
            cur.execute(
                "SELECT calories, protein_g FROM nutrition_facts "
                "WHERE LOWER(TRIM(ingredient)) = LOWER(TRIM(%s))",
                (name,),
            )
            rows = cur.fetchall()
            if not rows:
                missing.append(name)
                print(f"MISSING  {name}")
            else:
                kcal, protein = rows[0]
                print(f"found    {name:22} {kcal:>6} kcal  {protein:>5} g protein per 100 g")

    print(f"\n{len(names) - len(missing)} found, {len(missing)} missing")
    if missing:
        print("Missing: " + ", ".join(missing))


if __name__ == "__main__":
    main()
