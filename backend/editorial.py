"""Private editorial drafts and scheduled destinations."""
from contextlib import closing
from datetime import datetime, timezone
import json

from flask import Blueprint, abort, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

blueprint = Blueprint("editorial", __name__, url_prefix="/api/editorial")
SCHEMA = """
CREATE TABLE IF NOT EXISTS editorial_drafts (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    state TEXT NOT NULL DEFAULT 'draft',
    scheduled_at TEXT,
    payload TEXT NOT NULL,
    template_id INTEGER REFERENCES art_templates(id) ON DELETE SET NULL,
    sympla_id TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
)
"""


def db():
    from app import get_db_connection
    return closing(get_db_connection())


def limited_string(data, key, maximum, *, required=False):
    value = data.get(key, "")
    if not isinstance(value, str) or len(value) > maximum or (required and not value.strip()):
        raise ValueError(f"Invalid {key}")
    return value.strip()


def normalized_time(data, key):
    text = limited_string(data, key, 64)
    if not text:
        return None
    value = datetime.fromisoformat(text)
    if value.utcoffset() is None:
        raise ValueError(f"{key} must include a timezone offset")
    return value.astimezone(timezone.utc).isoformat()


def draft_payload(data):
    if not isinstance(data, dict):
        raise ValueError("Expected a draft object")
    kind = data.get("kind")
    if kind not in ("STANDARD", "EVENT", "OFFER", "PHOTO"):
        raise ValueError("Invalid publication type")
    text = limited_string(data, "summary", 1500, required=kind != "PHOTO")
    title = limited_string(data, "title", 300, required=kind in ("EVENT", "OFFER"))
    starts = normalized_time(data, "starts_at")
    ends = normalized_time(data, "ends_at")
    if kind in ("EVENT", "OFFER") and (not starts or not ends or starts >= ends):
        raise ValueError("Provide a start and end time for the event or offer")
    return {"provider": "google-business", "kind": kind, "summary": text, "title": title,
            "starts_at": starts, "ends_at": ends,
            "coupon": limited_string(data, "coupon", 100) if kind == "OFFER" else ""}


@blueprint.get("/drafts")
@jwt_required()
def list_drafts():
    with db() as conn:
        rows = conn.execute("""SELECT id,state,scheduled_at,payload,template_id,sympla_id,created_at
                              FROM editorial_drafts WHERE user_id=?
                              ORDER BY scheduled_at IS NULL, scheduled_at, id DESC LIMIT 200""",
                            (get_jwt_identity(),))
        return jsonify(items=[dict(row, payload=json.loads(row["payload"])) for row in rows])


@blueprint.post("/drafts")
@jwt_required()
def create_draft():
    data = request.get_json(silent=True)
    try:
        payload = draft_payload(data)
        scheduled_at = normalized_time(data, "scheduled_at")
        sympla_id = limited_string(data, "sympla_id", 160)
    except ValueError as error:
        return jsonify(error=str(error)), 400
    template_id = data.get("template_id")
    user_id = get_jwt_identity()
    with db() as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if template_id is not None and (type(template_id) is not int or not conn.execute(
            "SELECT 1 FROM art_templates WHERE id=? AND user_id=?", (template_id, user_id)
        ).fetchone()):
            abort(404)
        if payload["kind"] == "PHOTO" and template_id is None:
            return jsonify(error="Select an Edit Art template for a photo draft"), 400
        if sympla_id and not conn.execute("SELECT 1 FROM sympla_events WHERE user_id=? AND original_id=?",
                                          (user_id, sympla_id)).fetchone():
            abort(404)
        result = conn.execute("""INSERT INTO editorial_drafts(user_id,scheduled_at,payload,template_id,sympla_id)
                               VALUES (?,?,?,?,?)""",
                              (user_id, scheduled_at, json.dumps(payload), template_id, sympla_id or None))
    return jsonify(id=result.lastrowid, state="draft"), 201


@blueprint.delete("/drafts/<int:draft_id>")
@jwt_required()
def delete_draft(draft_id):
    with db() as conn, conn:
        result = conn.execute("DELETE FROM editorial_drafts WHERE id=? AND user_id=? AND state='draft'",
                              (draft_id, get_jwt_identity()))
        if not result.rowcount:
            abort(404)
    return "", 204


@blueprint.get("/sympla-events")
@jwt_required()
def event_options():
    with db() as conn:
        rows = conn.execute("""SELECT original_id,payload FROM sympla_events
                              WHERE user_id=? ORDER BY updated_at DESC LIMIT 100""",
                            (get_jwt_identity(),))
        items = []
        for row in rows:
            event = json.loads(row["payload"])
            if not event.get("cancelled"):
                items.append({"id": row["original_id"], "title": event["title"],
                              "starts_at": event["starts_at"], "release": event["release"]})
    return jsonify(items=items)
