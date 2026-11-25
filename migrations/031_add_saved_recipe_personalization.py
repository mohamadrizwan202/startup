"""
Link saved recipes to the personalized smoothie they came from.

Adds one nullable column and one partial unique index:
- saved_recipes.personalization_id
- one saved row per (user, personalization)

Existing saved recipes are not changed.

Run:
  python migrations/031_add_saved_recipe_personalization.py
Uses DATABASE_URL_MIGRATE, or DATABASE_URL (from .env locally).
"""

from __future__ import annotations

import os

import psycopg
from dotenv import load_dotenv


def upgrade(cur) -> None:
    cur.execute(
        """
        ALTER TABLE public.saved_recipes
        ADD COLUMN IF NOT EXISTS personalization_id VARCHAR(64)
        """
    )
    cur.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS
            saved_recipes_user_personalization_uidx
        ON public.saved_recipes(user_id, personalization_id)
        WHERE personalization_id IS NOT NULL
        """
    )


def verify(cur) -> None:
    cur.execute(
        """
        SELECT data_type, character_maximum_length
        FROM information_schema.columns
        WHERE table_schema = 'public'
          AND table_name = 'saved_recipes'
          AND column_name = 'personalization_id'
        """
    )
    row = cur.fetchone()
    if row is None:
        raise RuntimeError("saved_recipes.personalization_id was not created")

    data_type, max_length = row
    if data_type != "character varying" or max_length != 64:
        raise RuntimeError(
            "saved_recipes.personalization_id has unexpected schema: "
            f"data_type={data_type!r}, max_length={max_length!r}"
        )

    cur.execute(
        """
        SELECT 1 FROM pg_indexes
        WHERE schemaname = 'public'
          AND indexname = 'saved_recipes_user_personalization_uidx'
        """
    )
    if cur.fetchone() is None:
        raise RuntimeError("saved recipe personalization index is missing")


def main() -> None:
    load_dotenv(".env")
    database_url = (
        os.getenv("DATABASE_URL_MIGRATE")
        or os.getenv("DATABASE_URL")
    )
    if not database_url:
        raise RuntimeError("DATABASE_URL_MIGRATE or DATABASE_URL is required")

    conn = psycopg.connect(database_url)
    try:
        with conn.cursor() as cur:
            upgrade(cur)
            verify(cur)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    print("SUCCESS: saved_recipes personalization link is ready")


if __name__ == "__main__":
    main()
