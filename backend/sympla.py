"""Prepare local event drafts without making requests to publishing destinations."""
from contextlib import closing
from datetime import datetime, timedelta
from html import escape
import json
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

blueprint = Blueprint("sympla", __name__, url_prefix="/api/sympla")
SCHEMA = """
CREATE TABLE IF NOT EXISTS sympla_events (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    original_id TEXT NOT NULL,
    payload TEXT NOT NULL,
    revision INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, original_id)
)
"""
HISTORY_SCHEMA = """
CREATE TABLE IF NOT EXISTS sympla_event_revisions (
    user_id INTEGER NOT NULL,
    original_id TEXT NOT NULL,
    revision INTEGER NOT NULL,
    payload TEXT NOT NULL,
    recorded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, original_id, revision),
    FOREIGN KEY (user_id, original_id) REFERENCES sympla_events(user_id, original_id) ON DELETE CASCADE
)
"""
THEATRE_ZONE = ZoneInfo("America/Sao_Paulo")
WEEKDAYS = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")


def validated_url(value, suffix):
    parsed = urlsplit(value)
    host = parsed.hostname or ""
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in (None, 443):
        raise ValueError("Expected an HTTPS URL")
    if host != suffix and not host.endswith("." + suffix):
        raise ValueError("Unexpected host")
    return parsed.geturl()


def normalize_event(data):
    if not isinstance(data, dict):
        raise ValueError("Expected an event object")
    event = {}
    for key, limit in (("original_id", 160), ("title", 300), ("release", 12000),
                       ("starts_at", 40), ("ticket_url", 2048), ("image_url", 2048)):
        value = data.get(key)
        if not isinstance(value, str) or not 1 <= len(value.strip()) <= limit:
            raise ValueError(f"Invalid {key}")
        event[key] = value.strip()
    start = datetime.fromisoformat(event["starts_at"])
    if start.utcoffset() is None:
        raise ValueError("Event start must include a timezone offset")
    event["starts_at"] = start.astimezone(THEATRE_ZONE).isoformat()
    event["ticket_url"] = validated_url(event["ticket_url"], "sympla.com.br")
    event["image_url"] = validated_url(event["image_url"], "sympla.com.br")
    return event


def prepare_drafts(event):
    start = datetime.fromisoformat(event["starts_at"])
    date = f"{WEEKDAYS[start.weekday()]} ({start:%d/%m}) às {start:%H}h{start:%M}"
    tickets = escape(event["ticket_url"], quote=True)
    # The caller replaces the local placeholders after uploading the generated PNG.
    content = (
        '<!-- wp:columns --><div class="wp-block-columns">'
        '<!-- wp:column --><div class="wp-block-column">'
        '<!-- wp:image --><figure class="wp-block-image"><img src="{{ART_URL}}" alt=""/></figure>'
        '</div><!-- /wp:column -->'
        '<!-- wp:column --><div class="wp-block-column">'
        f'<p>{escape(event["title"])}</p><p><a href="{{{{ART_URL}}}}" download>Baixar arte</a></p>'
        f'<h2>Release</h2><p>{escape(event["release"]).replace(chr(10), "<br>")}</p>'
        f'<h2>Serviço</h2><p>{date}</p><p><a href="{tickets}">Ingressos</a></p>'
        '</div><!-- /wp:column --></div><!-- /wp:columns -->'
    )
    return {
        "art": {"template": "bse_FEED.png", "font": "League Spartan", "color": "#FFFFFF", "date": date},
        "wordpress": {"site": "https://tbbteatro.com", "categories": [13], "status": "draft",
                      "title": event["title"], "content": content, "requires_featured_media": True},
        "campaigns": [
            {"code": f"D{days:02}", "date": (start.date() - timedelta(days=days)).isoformat(),
             "requires_video": days == 7, "status": "draft"}
            for days in (30, 15, 7, 1, 0)
        ],
    }


def store_event(conn, user, event):
    serialized = json.dumps(event, sort_keys=True)
    row = conn.execute(
        """INSERT INTO sympla_events (user_id, original_id, payload) VALUES (?, ?, ?)
        ON CONFLICT (user_id, original_id) DO UPDATE SET
          revision = sympla_events.revision + (sympla_events.payload <> excluded.payload),
          updated_at = CASE WHEN sympla_events.payload <> excluded.payload
                            THEN CURRENT_TIMESTAMP ELSE sympla_events.updated_at END,
          payload = excluded.payload
        RETURNING revision""",
        (user, event["original_id"], serialized),
    ).fetchone()
    revision = row["revision"]
    conn.execute(
        "INSERT OR IGNORE INTO sympla_event_revisions (user_id, original_id, revision, payload) VALUES (?, ?, ?, ?)",
        (user, event["original_id"], revision, serialized),
    )
    return revision


@blueprint.post("/theatre/drafts")
@jwt_required()
def save_theatre_drafts():
    from app import get_db_connection
    try:
        event = normalize_event(request.get_json(silent=True))
    except ValueError as error:
        return jsonify(error=str(error)), 400
    with closing(get_db_connection()) as conn, conn:
        revision = store_event(conn, get_jwt_identity(), event)
    return jsonify(event=event, revision=revision, **prepare_drafts(event))
