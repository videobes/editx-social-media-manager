"""Global app credentials and account authorization for EditX."""
from base64 import b64encode
from contextlib import closing
from hashlib import sha256
import json
import os
import secrets
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener, ProxyHandler

import click
from cryptography.fernet import Fernet, InvalidToken
from flask import Blueprint, abort, jsonify, redirect, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from wordpress_draft import NoRedirect, WordPress, WordPressError

ORIGIN = "https://editx.videobes.com"
blueprint = Blueprint("integrations", __name__, url_prefix="/api/integrations")
META = "https://developers.facebook.com/apps/"
GOOGLE = "https://console.cloud.google.com/apis/credentials"
GOOGLE_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN = "https://oauth2.googleapis.com/token"
META_GRAPH = "https://graph.facebook.com/v27.0"
GOOGLE_USER = "https://openidconnect.googleapis.com/v1/userinfo"
APPS = {
    "wordpress": ("WordPress", "https://developer.wordpress.org/rest-api/",
                  "An Application Password and permission to edit drafts at tbbteatro.com.", ()),
    "meta": ("Meta", META, "App Review, Business Verification and Advanced Access as applicable.", ()),
    "instagram": ("Instagram", META, "Professional account, Instagram Login and Advanced Access.",
                  ("instagram_business_basic", "instagram_business_content_publish")),
    "facebook": ("Facebook", META, "Facebook Login for Business, Page access and Advanced Access.",
                 ("pages_show_list", "pages_read_engagement", "pages_manage_posts")),
    "whatsapp": ("WhatsApp", META, "Embedded Signup, Tech Provider verification and WhatsApp Business approval.",
                 ("whatsapp_business_management", "whatsapp_business_messaging")),
    "x": ("X", "https://developer.x.com/en/portal/dashboard", "OAuth 2.0 user authentication and eligible API access.",
          ("tweet.read", "tweet.write", "users.read", "offline.access")),
    "linkedin": ("LinkedIn", "https://www.linkedin.com/developers/apps", "Sign In with LinkedIn and Share on LinkedIn. Organization publishing requires separate approval.",
                 ("openid", "profile", "w_member_social")),
    "youtube": ("YouTube", GOOGLE, "YouTube Data API, Google OAuth consent verification and YouTube audit where applicable.",
                ("openid", "https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.readonly")),
    "google-business": ("Google Maps / Google Business Profile", GOOGLE, "Business Profile API access approval, Google OAuth verification and a managed location.",
                         ("openid", "https://www.googleapis.com/auth/business.manage")),
}
OAUTH = {
    "instagram": ("https://www.instagram.com/oauth/authorize", "https://api.instagram.com/oauth/access_token", ""),
    "facebook": ("https://www.facebook.com/v27.0/dialog/oauth", META_GRAPH + "/oauth/access_token", META_GRAPH + "/me?fields=id"),
    "x": ("https://x.com/i/oauth2/authorize", "https://api.x.com/2/oauth2/token", "https://api.x.com/2/users/me"),
    "linkedin": ("https://www.linkedin.com/oauth/v2/authorization", "https://www.linkedin.com/oauth/v2/accessToken", "https://api.linkedin.com/v2/userinfo"),
    "youtube": (GOOGLE_AUTH, GOOGLE_TOKEN, GOOGLE_USER),
    "google-business": (GOOGLE_AUTH, GOOGLE_TOKEN, GOOGLE_USER),
}
PKCE = {"x", "youtube", "google-business"}
PROBES = {
    "meta": "https://graph.facebook.com/",
    "instagram": "https://graph.instagram.com/",
    "facebook": "https://graph.facebook.com/",
    "whatsapp": "https://graph.facebook.com/",
    "x": "https://api.x.com/2/users/me",
    "linkedin": "https://api.linkedin.com/v2/userinfo",
    "youtube": "https://www.googleapis.com/discovery/v1/apis/youtube/v3/rest",
    "google-business": "https://mybusinessaccountmanagement.googleapis.com/v1/accounts",
}
SCHEMAS = (
    """CREATE TABLE IF NOT EXISTS general_admins (
       user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE)""",
    """CREATE TABLE IF NOT EXISTS integration_apps (
       provider TEXT PRIMARY KEY, secrets BLOB NOT NULL, approval TEXT NOT NULL,
       connectivity TEXT, checked_at TEXT, revision INTEGER NOT NULL DEFAULT 1)""",
    """CREATE TABLE IF NOT EXISTS integration_oauth_state (
       state_hash TEXT PRIMARY KEY, provider TEXT NOT NULL, user_id INTEGER NOT NULL
         REFERENCES users(id) ON DELETE CASCADE, verifier BLOB NOT NULL,
       revision INTEGER NOT NULL, expires INTEGER NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS integration_accounts (
       id INTEGER PRIMARY KEY, provider TEXT NOT NULL, user_id INTEGER NOT NULL
         REFERENCES users(id) ON DELETE CASCADE, subject TEXT NOT NULL, tokens BLOB NOT NULL,
       changed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
       UNIQUE(provider, user_id, subject))""",
)


def db():
    from app import get_db_connection
    return closing(get_db_connection())


def is_general_admin(user):
    with db() as conn:
        return conn.execute("SELECT 1 FROM general_admins WHERE user_id = ?", (user,)).fetchone() is not None


@click.command("set-general-admin")
@click.argument("email")
def set_general_admin(email):
    """Grant the EditX general administrator role from the host console."""
    with db() as conn, conn:
        user = conn.execute("SELECT id FROM users WHERE email = ?", (email.strip().lower(),)).fetchone()
        if user is None:
            raise click.ClickException("Account not found")
        conn.execute("INSERT OR IGNORE INTO general_admins (user_id) VALUES (?)", (user["id"],))
    click.echo("General administrator role assigned.")


def cipher():
    key = os.environ.get("EDITX_INTEGRATION_KEY")
    if not key:
        abort(503)
    return Fernet(key.encode())


def encrypt(value):
    return cipher().encrypt(json.dumps(value).encode())


def decrypt(value):
    try:
        return json.loads(cipher().decrypt(value))
    except InvalidToken:
        abort(503)


def redirect_uri(provider):
    return f"{ORIGIN}/api/integrations/{provider}/callback" if provider not in ("meta", "wordpress") else None


def credential_fields(provider):
    if provider == "wordpress":
        return ("username", "application_password")
    if provider in ("facebook", "whatsapp"):
        return ("client_id", "client_secret", "configuration_id")
    return ("client_id", "client_secret")


def provider_metadata(provider, config):
    name, portal, requirement, permissions = APPS[provider]
    configured = config is not None
    approval = config["approval"] if configured else "not_started"
    return {
        "provider": provider, "name": name, "portal": portal, "requirements": requirement,
        "permissions": permissions, "redirect_uri": redirect_uri(provider),
        "fields": credential_fields(provider),
        "configured": configured, "approval": approval,
        "connectable": configured and approval in ("testing", "approved") and provider in OAUTH,
        "implementation": "oauth" if provider in OAUTH else "configuration_only",
        "connectivity": config["connectivity"] if configured else None,
        "checked_at": config["checked_at"] if configured else None,
    }


@blueprint.get("/admin")
@jwt_required()
def admin_list():
    if not is_general_admin(get_jwt_identity()):
        abort(403)
    with db() as conn:
        rows = {row["provider"]: row for row in conn.execute(
            "SELECT provider, approval, connectivity, checked_at FROM integration_apps")}
    return jsonify(apps=[provider_metadata(provider, rows.get(provider)) for provider in APPS])


@blueprint.put("/admin/<provider>")
@jwt_required()
def admin_save(provider):
    if not is_general_admin(get_jwt_identity()):
        abort(403)
    if provider not in APPS:
        abort(404)
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or data.get("approval") not in ("not_started", "testing", "submitted", "approved", "rejected"):
        abort(400)
    with db() as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT secrets FROM integration_apps WHERE provider = ?", (provider,)).fetchone()
        config = decrypt(row["secrets"]) if row else {}
        for field in provider_metadata(provider, None)["fields"]:
            value = data.get(field)
            if value is not None and (not isinstance(value, str) or len(value) > 2048):
                abort(400)
            if value and value.strip():
                config[field] = value.strip()
        if provider == "facebook" and not config.get("configuration_id", "").isdigit():
            abort(400)
        if any(not config.get(field) for field in credential_fields(provider) if field != "configuration_id"):
            abort(400)
        conn.execute("""INSERT INTO integration_apps (provider, secrets, approval) VALUES (?, ?, ?)
                        ON CONFLICT(provider) DO UPDATE SET secrets=excluded.secrets,
                        approval=excluded.approval, connectivity=NULL, checked_at=NULL,
                        revision=integration_apps.revision + 1""",
                     (provider, encrypt(config), data["approval"]))
    return "", 204


def send_request(url, data=None, headers=None):
    opener = build_opener(ProxyHandler({}), NoRedirect())
    with opener.open(Request(url, data, headers or {}), timeout=6) as response:
        return response.read(262145)


@blueprint.post("/admin/<provider>/test")
@jwt_required()
def admin_test(provider):
    if not is_general_admin(get_jwt_identity()):
        abort(403)
    if provider not in APPS:
        abort(404)
    if provider == "wordpress":
        with db() as conn:
            row = conn.execute("SELECT secrets FROM integration_apps WHERE provider=?", (provider,)).fetchone()
        if row is None:
            return jsonify(connectivity="missing")
        config = decrypt(row["secrets"])
        try:
            identity = WordPress(config["username"], config["application_password"]).request("users/me")
            status = "verified" if isinstance(identity.get("id"), int) else "provider_error"
        except (WordPressError, AttributeError):
            status = "provider_error"
        with db() as conn, conn:
            conn.execute("UPDATE integration_apps SET connectivity=?, checked_at=CURRENT_TIMESTAMP WHERE provider=?",
                         (status, provider))
        return jsonify(connectivity=status)
    # This check reaches the official endpoint without sending credentials.
    try:
        send_request(PROBES[provider])
        status = "reachable"
    except HTTPError as error:
        status = "reachable" if error.code < 500 else "provider_error"
    except (OSError, URLError):
        status = "unreachable"
    with db() as conn, conn:
        conn.execute("UPDATE integration_apps SET connectivity=?, checked_at=CURRENT_TIMESTAMP WHERE provider=?",
                     (status, provider))
    return jsonify(connectivity=status)


@blueprint.get("/accounts")
@jwt_required()
def accounts():
    with db() as conn:
        rows = list(conn.execute("SELECT id, provider, changed_at FROM integration_accounts WHERE user_id = ?",
                                 (get_jwt_identity(),)))
        configured = {row["provider"]: row for row in conn.execute("SELECT provider, approval FROM integration_apps")}
    return jsonify(accounts=[dict(row) for row in rows],
                   providers=[provider for provider in OAUTH if provider in configured
                              and configured[provider]["approval"] in ("testing", "approved")])


@blueprint.delete("/accounts/<int:account_id>")
@jwt_required()
def disconnect(account_id):
    with db() as conn, conn:
        result = conn.execute("DELETE FROM integration_accounts WHERE id=? AND user_id=?",
                              (account_id, get_jwt_identity()))
        if not result.rowcount:
            abort(404)
    return "", 204


def digest(value):
    return sha256(value.encode()).hexdigest()


@blueprint.post("/<provider>/start")
@jwt_required()
def oauth_start(provider):
    if provider not in OAUTH:
        abort(404)
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(48)
    with db() as conn, conn:
        config = conn.execute("SELECT * FROM integration_apps WHERE provider=?", (provider,)).fetchone()
        if config is None or config["approval"] not in ("testing", "approved"):
            abort(409)
        credentials = decrypt(config["secrets"])
        now = int(time.time())
        conn.execute("DELETE FROM integration_oauth_state WHERE expires < ? OR (user_id=? AND provider=?)",
                     (now, get_jwt_identity(), provider))
        conn.execute("INSERT INTO integration_oauth_state VALUES (?, ?, ?, ?, ?, ?)",
                     (digest(state), provider, get_jwt_identity(), encrypt(verifier), config["revision"], now + 600))
    authorization = {"response_type": "code", "client_id": credentials["client_id"],
                     "redirect_uri": redirect_uri(provider), "scope": " ".join(APPS[provider][3]), "state": state}
    if provider in PKCE:
        authorization.update(code_challenge=b64encode(sha256(verifier.encode()).digest(),
                                                     altchars=b"-_").decode().rstrip("="), code_challenge_method="S256")
    if provider == "instagram":
        authorization.update(enable_fb_login="0", force_reauth="true", scope=",".join(APPS[provider][3]))
    if provider == "facebook":
        authorization.pop("scope")
        authorization["config_id"] = credentials["configuration_id"]
    if provider in ("youtube", "google-business"):
        authorization.update(access_type="offline", prompt="consent select_account")
    response = jsonify(url=OAUTH[provider][0] + "?" + urlencode(authorization))
    response.set_cookie("__Secure-editx-oauth", state, secure=True, httponly=True, samesite="Lax",
                        max_age=600, path="/api/integrations/")
    return response


def exchange(provider, code, verifier, credentials):
    fields = {"grant_type": "authorization_code", "code": code, "redirect_uri": redirect_uri(provider),
              "client_id": credentials["client_id"]}
    headers = {"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"}
    if provider == "x":
        pair = f'{credentials["client_id"]}:{credentials["client_secret"]}'
        headers["Authorization"] = "Basic " + b64encode(pair.encode()).decode()
    else:
        fields["client_secret"] = credentials["client_secret"]
    if provider in PKCE:
        fields["code_verifier"] = verifier
    token_url, identity_url = OAUTH[provider][1:]
    if provider == "facebook":
        fields.pop("grant_type")
        raw = send_request(token_url + "?" + urlencode(fields), headers={"Accept": "application/json"})
    elif provider == "instagram":
        boundary = secrets.token_hex(24)
        multipart = "".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'
                            for key, value in fields.items()) + f"--{boundary}--\r\n"
        raw = send_request(token_url, multipart.encode(),
                           {"Content-Type": f"multipart/form-data; boundary={boundary}"})
    else:
        raw = send_request(token_url, urlencode(fields).encode(), headers)
    tokens = json.loads(raw)
    if provider == "instagram":
        if "data" in tokens:
            results = tokens["data"]
            if not isinstance(results, list) or len(results) != 1:
                raise ValueError("Invalid Instagram token response")
            tokens = results[0]
        subject = str(tokens.get("user_id", ""))
        if not subject.isdigit() or not tokens.get("access_token"):
            raise ValueError("Invalid Instagram account response")
        query = urlencode({"grant_type": "ig_exchange_token", "client_secret": credentials["client_secret"],
                           "access_token": tokens["access_token"]})
        long_token = json.loads(send_request("https://graph.instagram.com/access_token?" + query))
        tokens.update(long_token)
    if "expires_in" in tokens:
        tokens["expires_at"] = int(time.time()) + int(tokens["expires_in"])
    if provider == "instagram":
        return subject, tokens
    identity = json.loads(send_request(identity_url, headers={"Authorization": "Bearer " + tokens["access_token"]}))
    if provider == "x":
        subject = identity["data"]["id"]
    elif provider == "facebook":
        subject = identity["id"]
    else:
        subject = identity["sub"]
    if not isinstance(subject, str) or not 1 <= len(subject) <= 256:
        raise ValueError("Invalid provider account identifier")
    return subject, tokens


@blueprint.get("/<provider>/callback")
def oauth_callback(provider):
    state = request.args.get("state", "")
    browser_state = request.cookies.get("__Secure-editx-oauth", "")
    code = request.args.get("code", "")
    if provider not in OAUTH or not 1 <= len(state) <= 128 or not secrets.compare_digest(state, browser_state):
        abort(400)
    with db() as conn, conn:
        row = conn.execute("""DELETE FROM integration_oauth_state WHERE state_hash=? AND provider=?
                           AND expires >= ? RETURNING *""", (digest(state), provider, int(time.time()))).fetchone()
        config = conn.execute("SELECT * FROM integration_apps WHERE provider=?", (provider,)).fetchone()
    if row is None or config is None or config["revision"] != row["revision"]:
        abort(400)
    status = "failed"
    if 1 <= len(code) <= 4096 and not request.args.get("error"):
        try:
            subject, tokens = exchange(provider, code, decrypt(row["verifier"]), decrypt(config["secrets"]))
            with db() as conn, conn:
                conn.execute("""INSERT INTO integration_accounts(provider,user_id,subject,tokens)
                             VALUES (?,?,?,?) ON CONFLICT(provider,user_id,subject) DO UPDATE SET
                             tokens=excluded.tokens, changed_at=CURRENT_TIMESTAMP""",
                             (provider, row["user_id"], subject, encrypt(tokens)))
            status = "connected"
        except (OSError, URLError, KeyError, TypeError, ValueError):
            pass
    response = redirect("/connected-accounts?result=" + status, code=303)
    response.delete_cookie("__Secure-editx-oauth", path="/api/integrations/", secure=True, httponly=True, samesite="Lax")
    return response


@blueprint.get("/legal/<document>")
@jwt_required(optional=True)
def legal_document(document):
    from pathlib import Path

    files = {"privacy": "PRIVACIDADE.md", "terms": "TERMOS.md", "deletion": "EXCLUSAO.md"}
    if document not in files:
        abort(404)
    if os.environ.get("EDITX_LEGAL_APPROVED") != "true" and not (
        get_jwt_identity() and is_general_admin(get_jwt_identity())
    ):
        abort(404)
    return jsonify(text=(Path(__file__).parent / "legal" / files[document]).read_text(encoding="utf-8"))
