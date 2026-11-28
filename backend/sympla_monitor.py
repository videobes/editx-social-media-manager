"""Read explicitly configured events from the official producer API."""
from contextlib import closing
from datetime import datetime
from html.parser import HTMLParser
import json
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener

from app import get_db_connection
from sympla import THEATRE_ZONE, normalize_event, store_event
from wordpress_draft import NoRedirect

EVENT_ID = re.compile(r"[a-zA-Z0-9_-]{1,128}\Z")


class ReleaseText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)

    def handle_endtag(self, tag):
        if tag in {"p", "div", "br", "li"}:
            self.parts.append("\n")


def map_event(data, event_id):
    if not isinstance(data, dict) or data.get("id") != event_id:
        raise ValueError("Unexpected producer API event")
    if data.get("private_event") != 0 or data.get("published") != 1:
        raise ValueError("Event is not publicly listed")
    start = datetime.fromisoformat(data["start_date"])
    if start.utcoffset() is None:
        start = start.replace(tzinfo=THEATRE_ZONE)
    release = ReleaseText()
    release.feed(data["detail"])
    event = normalize_event({
        "original_id": event_id, "title": data["name"], "release": "".join(release.parts),
        "starts_at": start.isoformat(), "ticket_url": data["url"], "image_url": data["image"],
    })
    event["cancelled"] = data.get("cancelled") == 1
    return event


def fetch_event(token, event_id):
    url = "https://api.sympla.com.br/public/v1.6.0/events/" + event_id
    url += "?" + urlencode({"timezone": "America/Sao_Paulo"})
    request = Request(url, headers={"s_token": token, "Accept": "application/json"})
    with build_opener(NoRedirect()).open(request, timeout=8) as response:
        body = response.read(512 * 1024 + 1)
    if len(body) > 512 * 1024:
        raise ValueError("Event response exceeded the size limit")
    return map_event(json.loads(body)["data"], event_id)


def monitor(config):
    user, token, events = config["user_id"], config["token"], config["event_ids"]
    if type(user) is not int or user < 1 or not isinstance(token, str) or not token:
        raise ValueError("Invalid monitor configuration")
    if not isinstance(events, list) or not 1 <= len(events) <= 20:
        raise ValueError("Configure between 1 and 20 event IDs")
    if any(not isinstance(item, str) or not EVENT_ID.fullmatch(item) for item in events):
        raise ValueError("Invalid event ID")
    with closing(get_db_connection()) as conn:
        if conn.execute("SELECT 1 FROM users WHERE id = ?", (user,)).fetchone() is None:
            raise ValueError("Monitor owner does not exist")
    failed = 0
    for index, event_id in enumerate(dict.fromkeys(events), start=1):
        try:
            event = fetch_event(token, event_id)
            with closing(get_db_connection()) as conn, conn:
                revision = store_event(conn, user, event)
            print(f"Event {index}: revision {revision}")
        except HTTPError as error:
            print(f"Event {index}: producer API HTTP {error.code}", file=sys.stderr)
            failed += 1
            if error.code in (401, 403, 429):
                break
        except (URLError, OSError, ValueError, KeyError, TypeError):
            print(f"Event {index}: producer response unavailable or invalid", file=sys.stderr)
            failed += 1
    return failed


if __name__ == "__main__":
    try:
        raise SystemExit(bool(monitor(json.loads(sys.stdin.buffer.read(32768)))))
    except (KeyError, ValueError, TypeError):
        raise SystemExit("Invalid monitor configuration") from None
