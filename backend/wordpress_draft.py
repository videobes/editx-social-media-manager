"""Operator-only staging adapter using a WordPress attachment already on site."""
import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

from sympla import normalize_event, prepare_drafts


class WordPressError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class WordPress:
    def __init__(self, username, application_password):
        if not username or not application_password or ":" in username:
            raise WordPressError("A WordPress user and application password are required")
        self.authorization = "Basic " + b64encode(f"{username}:{application_password}".encode()).decode()
        self.opener = build_opener(NoRedirect())

    def request(self, endpoint, query=None, payload=None):
        url = "https://tbbteatro.com/wp-json/wp/v2/" + endpoint
        if query:
            url += "?" + urlencode(query)
        body = json.dumps(payload).encode() if payload is not None else None
        request = Request(url, body, {"Authorization": self.authorization, "Content-Type": "application/json"})
        try:
            with self.opener.open(request, timeout=10) as response:
                return json.loads(response.read(1024 * 1024))
        except HTTPError as error:
            raise WordPressError(f"WordPress returned HTTP {error.code}") from None
        except (URLError, OSError, ValueError):
            raise WordPressError("WordPress returned an inconclusive response") from None


def draft_slug(event):
    return "editx-sympla-" + sha256(event["original_id"].encode()).hexdigest()[:24]


def find_existing(wordpress, slug):
    results = wordpress.request("posts", {"context": "edit", "status": "any", "slug": slug, "per_page": 2})
    if not isinstance(results, list) or len(results) > 1:
        raise WordPressError("Draft lookup was inconclusive")
    if not results:
        return None
    match = results[0]
    if not isinstance(match, dict) or match.get("slug") != slug or type(match.get("id")) is not int:
        raise WordPressError("Draft lookup returned an unexpected record")
    return match["id"]


def verify(wordpress, post_id, attachment_id):
    post = wordpress.request(f"posts/{post_id}", {"context": "edit"})
    if post["status"] != "draft" or post["featured_media"] != attachment_id or 13 not in post["categories"]:
        raise WordPressError("WordPress returned a record that differs from the expected draft")
    return {"post_id": post_id, "status": "draft_verified", "featured_media": attachment_id}


def submit_draft(wordpress, event, attachment_id):
    slug = draft_slug(event)
    existing = find_existing(wordpress, slug)
    if existing is not None:
        return verify(wordpress, existing, attachment_id)
    attachment = wordpress.request(f"media/{attachment_id}", {"context": "edit"})
    source_url = attachment.get("source_url", "")
    if attachment.get("id") != attachment_id or attachment.get("mime_type") != "image/png":
        raise WordPressError("The selected attachment must be a PNG")
    if urlsplit(source_url).scheme != "https":
        raise WordPressError("The attachment URL must use HTTPS")
    draft = prepare_drafts(event)["wordpress"]
    payload = {
        "title": draft["title"],
        "content": draft["content"].replace("{{ART_URL}}", escape(source_url, quote=True)),
        "slug": slug,
        "status": "draft",
        "featured_media": attachment_id,
        "categories": draft["categories"],
    }
    try:
        response = wordpress.request("posts", payload=payload)
        post_id = response.get("id") if isinstance(response, dict) else None
    except WordPressError:
        post_id = None
    if type(post_id) is not int:
        post_id = find_existing(wordpress, slug)
    if post_id is None:
        raise WordPressError("Draft creation remains unconfirmed. Check WordPress before resubmitting.")
    return verify(wordpress, post_id, attachment_id)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", type=Path, help="Local JSON file with normalized Sympla event fields")
    parser.add_argument("--media-id", type=int)
    parser.add_argument("--submit-draft", action="store_true", help="Write a draft to the configured theatre site")
    args = parser.parse_args()
    try:
        with args.event.open("rb") as source:
            event = normalize_event(json.loads(source.read(65536)))
        if args.submit_draft:
            if not args.media_id or args.media_id < 1:
                raise WordPressError("A positive --media-id is required")
            username, password = os.getenv("EDITX_WP_USER"), os.getenv("EDITX_WP_APP_PASSWORD")
            if not (username and password):
                from integrations import db, decrypt
                with db() as conn:
                    row = conn.execute("SELECT secrets FROM integration_apps WHERE provider='wordpress'").fetchone()
                if row:
                    config = decrypt(row["secrets"])
                    username, password = config["username"], config["application_password"]
            client = WordPress(username, password)
            result = submit_draft(client, event, args.media_id)
        else:
            result = prepare_drafts(event)["wordpress"]
        print(json.dumps(result, ensure_ascii=False))
    except (OSError, ValueError, WordPressError) as error:
        raise SystemExit(str(error)) from None


if __name__ == "__main__":
    main()
