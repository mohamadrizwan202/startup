"""
Keep demo menus in the database, so the Growth Agent can make /demo/<slug>
pages without a code change or deploy (see demo_store.py and demo_api.py).

Creates one table:
- demo_pages: slug, business, data (JSON text), status (draft/published),
  preview_token (secret link for reviewing a draft), timestamps

The hand-written demos in demo_menus.py are not changed.

Run:
  python migrations/037_create_demo_pages.py
Uses DATABASE_URL_MIGRATE, or DATABASE_URL (from .env locally).
"""

from __future__ import annotations

import os

import psycopg
from dotenv import load_dotenv


def upgrade(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS public.demo_pages (
            slug VARCHAR(64) PRIMARY KEY,
            business TEXT NOT NULL,
            data TEXT NOT NULL,
            status VARCHAR(12) NOT NULL DEFAULT 'draft'
                CHECK (status IN ('draft', 'published')),
            preview_token VARCHAR(48) NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            published_at TIMESTAMPTZ
        )
        """
    )
    # The app's runtime role reads and writes demo pages (no deletes needed).
    cur.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_runtime') THEN
                GRANT SELECT, INSERT, UPDATE ON public.demo_pages TO app_runtime;
            END IF;
        END $$
        """
    )


def verify(cur) -> None:
    cur.execute(
        """
        SELECT column_name FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'demo_pages'
        """
    )
    columns = {row[0] for row in cur.fetchall()}
    expected = {"slug", "business", "data", "status", "preview_token",
                "created_at", "updated_at", "published_at"}
    missing = expected - columns
    if missing:
        raise RuntimeError(f"demo_pages is missing columns: {sorted(missing)}")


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

    print("SUCCESS: demo_pages is ready")


if __name__ == "__main__":
    main()
