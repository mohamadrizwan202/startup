"""
Count how often each café's menu page is opened (see menus.record_open).

One number per café, per day, per source ("qr" or "link"). Nothing about the visitor is saved.

Run:
  python migrations/039_menu_opens.py
Uses DATABASE_URL_MIGRATE, or DATABASE_URL (from .env locally).
"""

from __future__ import annotations

import os

import psycopg
from dotenv import load_dotenv


def upgrade(cur) -> None:
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS public.menu_opens (
            slug VARCHAR(64) NOT NULL,
            day DATE NOT NULL DEFAULT CURRENT_DATE,
            source VARCHAR(8) NOT NULL,
            opens INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (slug, day, source)
        )
        """
    )
    cur.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'app_runtime') THEN
                GRANT SELECT, INSERT, UPDATE ON public.menu_opens TO app_runtime;
            END IF;
        END $$
        """
    )


def verify(cur) -> None:
    cur.execute("SELECT to_regclass('public.menu_opens')")
    if cur.fetchone()[0] is None:
        raise RuntimeError("menu_opens was not created")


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

    print("SUCCESS: the menu open counter is ready")


if __name__ == "__main__":
    main()
