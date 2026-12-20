"""
Count opens of demo pages, so the Growth Agent can show "Opened 2×" for a
restaurant that watched its demo (see demo_store.record_view and
GET /api/demo/views).

Adds to demo_pages:
- view_count: real visits to the published page (bots and the owner's preview don't count)
- last_viewed_at

Run:
  python migrations/038_demo_page_views.py
Uses DATABASE_URL_MIGRATE, or DATABASE_URL (from .env locally).
"""

from __future__ import annotations

import os

import psycopg
from dotenv import load_dotenv


def upgrade(cur) -> None:
    cur.execute("ALTER TABLE public.demo_pages ADD COLUMN IF NOT EXISTS view_count INTEGER NOT NULL DEFAULT 0")
    cur.execute("ALTER TABLE public.demo_pages ADD COLUMN IF NOT EXISTS last_viewed_at TIMESTAMPTZ")


def verify(cur) -> None:
    cur.execute(
        """
        SELECT column_name FROM information_schema.columns
        WHERE table_schema = 'public' AND table_name = 'demo_pages'
        """
    )
    columns = {row[0] for row in cur.fetchall()}
    missing = {"view_count", "last_viewed_at"} - columns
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

    print("SUCCESS: demo page views are ready")


if __name__ == "__main__":
    main()
