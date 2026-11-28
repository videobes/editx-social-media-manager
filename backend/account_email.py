"""One-time email verification and password recovery."""
from base64 import b64decode
from contextlib import closing
from email.headerregistry import Address
from email.message import EmailMessage
from hashlib import sha256
import os
import secrets
import smtplib
import ssl
import time

from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash

ORIGIN = "https://editx.videobes.com"
blueprint = Blueprint("account_email", __name__, url_prefix="/api")
SCHEMAS = (
    """CREATE TABLE IF NOT EXISTS account_security (
       user_id INTEGER PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
       pending_verification INTEGER NOT NULL DEFAULT 0, session_version INTEGER NOT NULL DEFAULT 0)""",
    """CREATE TABLE IF NOT EXISTS account_email_tokens (
       digest TEXT PRIMARY KEY, purpose TEXT NOT NULL, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
       expires INTEGER NOT NULL, UNIQUE(user_id,purpose))""",
)


def smtp_password():
    encoded = os.environ.get("EDITX_SMTP_PASSWORD_B64")
    if encoded:
        return b64decode(encoded, validate=True).decode()
    return os.environ.get("EDITX_SMTP_PASSWORD", "")


def enabled():
    return bool(smtp_password()) and all(os.environ.get("EDITX_SMTP_" + name) for name in ("HOST", "FROM", "USER"))


def deliver(address, purpose, token):
    route = "set-verification" if purpose == "verify" else "password-new"
    action = "Confirm your EditX email" if purpose == "verify" else "Reset your EditX password"
    message = EmailMessage()
    message["Subject"] = action
    message["From"] = Address(
        display_name=os.environ.get("EDITX_SMTP_FROM_NAME", "EditX (não responda)"),
        addr_spec=os.environ["EDITX_SMTP_FROM"],
    )
    message["To"] = address
    message.set_content(f"{action}\n\n{ORIGIN}/auth/{route}#token={token}\n\nIgnore this message if you did not request it.")
    with smtplib.SMTP_SSL(os.environ["EDITX_SMTP_HOST"], int(os.environ.get("EDITX_SMTP_PORT", "465")),
                          timeout=7, context=ssl.create_default_context()) as smtp:
        smtp.login(os.environ["EDITX_SMTP_USER"], smtp_password())
        smtp.send_message(message)


def issue(conn, user_id, purpose):
    token = secrets.token_urlsafe(32)
    conn.execute("DELETE FROM account_email_tokens WHERE expires < ?", (int(time.time()),))
    conn.execute("""INSERT INTO account_email_tokens VALUES (?, ?, ?, ?)
                 ON CONFLICT(user_id,purpose) DO UPDATE SET digest=excluded.digest,expires=excluded.expires""",
                 (sha256(token.encode()).hexdigest(), purpose, user_id, int(time.time()) + (86400 if purpose == "verify" else 1800)))
    return token


def security(user_id):
    from app import get_db_connection
    with closing(get_db_connection()) as conn:
        row = conn.execute("SELECT * FROM account_security WHERE user_id=?", (user_id,)).fetchone()
        return (bool(row["pending_verification"]), row["session_version"]) if row else (False, 0)


@blueprint.post("/email/<purpose>/request")
def request_email(purpose):
    from app import allow_auth_attempt, get_db_connection
    if purpose not in ("verify", "reset"):
        return "", 404
    if not enabled():
        return jsonify(error="Email service unavailable"), 503
    data = request.get_json(silent=True)
    email = data.get("email", "") if isinstance(data, dict) else ""
    if not isinstance(email, str) or not 3 <= len(email) <= 254:
        return jsonify(error="Invalid email"), 400
    email = email.strip().lower()
    if not allow_auth_attempt("email-" + purpose, email):
        return jsonify(error="Too many attempts"), 429
    with closing(get_db_connection()) as conn, conn:
        row = conn.execute("""SELECT users.id, COALESCE(pending_verification,0) AS pending FROM users
                           LEFT JOIN account_security ON account_security.user_id=users.id WHERE email=?""", (email,)).fetchone()
        token = issue(conn, row["id"], purpose) if row and (purpose == "reset" or row["pending"]) else None
    if token:
        try:
            deliver(email, purpose, token)
        except (OSError, ValueError, smtplib.SMTPException):
            pass
    return "", 202


@blueprint.post("/email/<purpose>/confirm")
def confirm_email(purpose):
    from app import get_db_connection
    if purpose not in ("verify", "reset"):
        return "", 404
    data = request.get_json(silent=True)
    token = data.get("token", "") if isinstance(data, dict) else ""
    if not isinstance(token, str) or not 32 <= len(token) <= 96:
        return jsonify(error="Invalid or expired link"), 400
    password = data.get("password")
    if purpose == "reset" and (not isinstance(password, str) or not 12 <= len(password) <= 256):
        return jsonify(error="Invalid password"), 400
    with closing(get_db_connection()) as conn, conn:
        row = conn.execute("DELETE FROM account_email_tokens WHERE digest=? AND purpose=? AND expires>=? RETURNING user_id",
                           (sha256(token.encode()).hexdigest(), purpose, int(time.time()))).fetchone()
        if row is None:
            return jsonify(error="Invalid or expired link"), 400
        user_id = row["user_id"]
        if purpose == "verify":
            conn.execute("UPDATE account_security SET pending_verification=0 WHERE user_id=?", (user_id,))
        else:
            conn.execute("UPDATE users SET password_hash=? WHERE id=?", (generate_password_hash(password), user_id))
            conn.execute("DELETE FROM integration_oauth_state WHERE user_id=?", (user_id,))
            conn.execute("""INSERT INTO account_security(user_id,session_version) VALUES (?,1)
                         ON CONFLICT(user_id) DO UPDATE SET session_version=session_version+1""", (user_id,))
    return "", 204
