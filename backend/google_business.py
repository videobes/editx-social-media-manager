"""Read managed Maps locations and their publication history."""
import json
import re
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode

from flask import abort, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from integrations import GOOGLE_TOKEN, blueprint, db, decrypt, encrypt, send_request

ACCOUNTS = "https://mybusinessaccountmanagement.googleapis.com/v1/accounts"
LOCATIONS = "https://mybusinessbusinessinformation.googleapis.com/v1/"
POSTS = "https://mybusiness.googleapis.com/v4/"
NUMBER = re.compile(r"[0-9]{1,30}\Z")


def google_json(url, token):
    return json.loads(send_request(url, headers={"Authorization": "Bearer " + token}))


def access_token(account_id):
    with db() as conn:
        row = conn.execute("""SELECT a.tokens, i.secrets FROM integration_accounts a
                              JOIN integration_apps i ON i.provider=a.provider
                              WHERE a.id=? AND a.user_id=? AND a.provider='google-business'""",
                           (account_id, get_jwt_identity())).fetchone()
    if row is None:
        abort(404)
    tokens = decrypt(row["tokens"])
    if tokens.get("expires_at", 0) <= int(time.time()) + 60:
        if not tokens.get("refresh_token"):
            abort(409)
        credentials = decrypt(row["secrets"])
        form = urlencode({"grant_type": "refresh_token", "refresh_token": tokens["refresh_token"],
                          "client_id": credentials["client_id"], "client_secret": credentials["client_secret"]})
        fresh = json.loads(send_request(GOOGLE_TOKEN, form.encode(),
                                        {"Content-Type": "application/x-www-form-urlencoded"}))
        tokens.update(fresh, expires_at=int(time.time()) + int(fresh["expires_in"]))
        with db() as conn, conn:
            conn.execute("UPDATE integration_accounts SET tokens=? WHERE id=? AND user_id=? AND tokens=?",
                         (encrypt(tokens), account_id, get_jwt_identity(), row["tokens"]))
    return tokens["access_token"]


def limit_page():
    token = request.args.get("page", "")
    if len(token) > 2048:
        abort(400)
    return {"pageToken": token} if token else {}


def provider_failure(error):
    if isinstance(error, HTTPError):
        if error.code == 401:
            return jsonify(error="reconnect_required"), 409
        if error.code == 403:
            return jsonify(error="provider_permission_required"), 403
        if error.code == 429:
            return jsonify(error="provider_quota"), 429
    return jsonify(error="provider_unavailable"), 502


@blueprint.get("/google-business/<int:account_id>/businesses")
@jwt_required()
def businesses(account_id):
    try:
        query = urlencode(limit_page())
        data = google_json(ACCOUNTS + ("?" + query if query else ""), access_token(account_id))
        return jsonify(items=[{"id": row["name"].removeprefix("accounts/"), "name": row.get("accountName")}
                              for row in data.get("accounts", []) if row["name"].startswith("accounts/")],
                       next_page=data.get("nextPageToken"))
    except (OSError, URLError, ValueError, KeyError) as error:
        return provider_failure(error)


@blueprint.get("/google-business/<int:account_id>/businesses/<business_id>/locations")
@jwt_required()
def locations(account_id, business_id):
    if not NUMBER.fullmatch(business_id):
        abort(400)
    try:
        params = {"readMask": "name,title,storefrontAddress,latlng,metadata", **limit_page()}
        data = google_json(f"{LOCATIONS}accounts/{business_id}/locations?{urlencode(params)}", access_token(account_id))
        return jsonify(items=data.get("locations", []), next_page=data.get("nextPageToken"))
    except (OSError, URLError, ValueError, KeyError) as error:
        return provider_failure(error)


@blueprint.get("/google-business/<int:account_id>/businesses/<business_id>/locations/<location_id>/posts")
@jwt_required()
def local_posts(account_id, business_id, location_id):
    if not NUMBER.fullmatch(business_id) or not NUMBER.fullmatch(location_id):
        abort(400)
    try:
        query = urlencode(limit_page())
        data = google_json(f"{POSTS}accounts/{business_id}/locations/{location_id}/localPosts"
                           + ("?" + query if query else ""), access_token(account_id))
        return jsonify(items=data.get("localPosts", []), next_page=data.get("nextPageToken"))
    except (OSError, URLError, ValueError, KeyError) as error:
        return provider_failure(error)
