"""Private API the Growth Agent uses to make demo pages.

Every call needs "Authorization: Bearer <DEMO_API_TOKEN>" (set the same value in
both apps' Render environments). Without the token set, the API is off.

  GET  /api/demo/ingredients          -> {"ingredients": [names]}
  PUT  /api/demo/<slug>               -> create or replace a draft
  POST /api/demo/<slug>/publish       -> make /demo/<slug> public
  POST /api/demo/<slug>/unpublish     -> back to draft (link stops working)
  GET  /api/demo/<slug>               -> status and links
  GET  /api/demo/numbers?slugs=a,b     -> calories and protein of each demo's dishes
  GET  /api/demo/views?slugs=a,b       -> how often each published demo was opened

Replies: {"slug", "status", "url", "preview_url"}; refused demos get 422 with
{"problems": [...]} so the agent can fix and retry.
"""

from __future__ import annotations

import hmac
import os

from flask import Blueprint, jsonify, request, url_for

import demo_store

bp = Blueprint("demo_api", __name__)


def _authorized() -> bool:
    expected = (os.getenv("DEMO_API_TOKEN") or "").strip()
    given = request.headers.get("Authorization", "")
    return bool(expected) and given.startswith("Bearer ") and hmac.compare_digest(given[7:].strip(), expected)


@bp.before_request
def _guard():
    if not (os.getenv("DEMO_API_TOKEN") or "").strip():
        return jsonify({"error": "not_configured"}), 503
    if not _authorized():
        return jsonify({"error": "unauthorized"}), 401
    return None


def _links(row):
    return {
        "slug": row["slug"],
        "status": row["status"],
        "url": url_for("business_demo", slug=row["slug"], _external=True),
        "preview_url": url_for("business_demo", slug=row["slug"], preview=row["preview_token"], _external=True),
    }


@bp.get("/api/demo/ingredients")
def ingredients():
    return jsonify({"ingredients": demo_store.ingredient_names()})


@bp.put("/api/demo/<slug>")
def save(slug):
    try:
        row = demo_store.save_draft(slug, request.get_json(silent=True))
    except demo_store.DemoError as exc:
        return jsonify({"error": "refused", "problems": exc.problems}), 422
    return jsonify(_links(row))


@bp.get("/api/demo/views")
def view_counts():
    """Opens of published demos: ?slugs=a,b,c (up to 200)."""
    slugs = [x for x in (request.args.get("slugs") or "").split(",") if x]
    return jsonify({"views": demo_store.views(slugs)})


@bp.get("/api/demo/numbers")
def numbers():
    """Calories and protein per dish, for the emails: ?slugs=a,b,c (up to 60)."""
    slugs = [x.strip().lower() for x in (request.args.get("slugs") or "").split(",") if x.strip()][:60]
    return jsonify({"numbers": {s: demo_store.dish_numbers(s) for s in slugs}})


@bp.get("/api/demo/<slug>")
def show(slug):
    row = demo_store.get_row(slug)
    return (jsonify(_links(row)), 200) if row else (jsonify({"error": "not_found"}), 404)


@bp.post("/api/demo/<slug>/publish")
def publish(slug):
    row = demo_store.set_status(slug, "published") if demo_store.get_row(slug) else None
    return (jsonify(_links(row)), 200) if row else (jsonify({"error": "not_found"}), 404)


@bp.post("/api/demo/<slug>/unpublish")
def unpublish(slug):
    row = demo_store.set_status(slug, "draft") if demo_store.get_row(slug) else None
    return (jsonify(_links(row)), 200) if row else (jsonify({"error": "not_found"}), 404)
