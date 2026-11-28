"""Authenticated storage and deterministic rendering for Edit Art."""
from contextlib import closing
from io import BytesIO

from flask import Blueprint, jsonify, request, send_file
from flask_jwt_extended import get_jwt_identity, jwt_required
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

blueprint = Blueprint("edit_art", __name__, url_prefix="/api/edit-art")
MAX_DIMENSION = 4096
MAX_BACKGROUND = 4 * 1024 * 1024
MAX_FONT = 512 * 1024

SCHEMA = """
CREATE TABLE IF NOT EXISTS art_templates (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    width INTEGER NOT NULL,
    height INTEGER NOT NULL,
    background BLOB,
    font BLOB
)
"""


def database():
    from app import get_db_connection
    return closing(get_db_connection())


@blueprint.get("/templates")
@jwt_required()
def list_templates():
    with database() as conn:
        rows = conn.execute(
            "SELECT id, name, width, height FROM art_templates WHERE user_id = ? ORDER BY id DESC",
            (get_jwt_identity(),),
        )
        return jsonify(templates=[dict(row) for row in rows])


def validate_background(data, size):
    if not data:
        return
    try:
        with Image.open(BytesIO(data), formats=["PNG", "JPEG"]) as image:
            if image.size != size:
                raise ValueError("Background dimensions must match the canvas")
            image.verify()
    except (OSError, UnidentifiedImageError, Image.DecompressionBombError) as error:
        raise ValueError("Invalid PNG or JPEG") from error


def load_font(data, size):
    return ImageFont.truetype(BytesIO(data), size) if data else ImageFont.load_default(size=size)


@blueprint.post("/templates")
@jwt_required()
def save_template():
    request.max_content_length = MAX_BACKGROUND + MAX_FONT + 65536
    try:
        name = request.form.get("name", "").strip()
        width = int(request.form.get("width", "0"))
        height = int(request.form.get("height", "0"))
        if not 1 <= len(name) <= 100 or not all(1 <= n <= MAX_DIMENSION for n in (width, height)):
            raise ValueError("Provide a name and dimensions between 1 and 4096 pixels")
        background = request.files.get("background")
        background_data = background.read(MAX_BACKGROUND + 1) if background else None
        font = request.files.get("font")
        font_data = font.read(MAX_FONT + 1) if font else None
        if len(background_data or b"") > MAX_BACKGROUND or len(font_data or b"") > MAX_FONT:
            raise ValueError("An uploaded file exceeds its size limit")
        validate_background(background_data, (width, height))
        if font_data:
            load_font(font_data, 24)
    except (ValueError, OSError) as error:
        return jsonify(error=str(error)), 400

    with database() as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        user = get_jwt_identity()
        count = conn.execute("SELECT count(*) FROM art_templates WHERE user_id = ?", (user,)).fetchone()[0]
        if count >= 20:
            return jsonify(error="Template limit reached"), 409
        cursor = conn.execute(
            "INSERT INTO art_templates (user_id, name, width, height, background, font) VALUES (?, ?, ?, ?, ?, ?)",
            (user, name, width, height, background_data, font_data),
        )
        return jsonify(id=cursor.lastrowid), 201


@blueprint.delete("/templates/<int:template_id>")
@jwt_required()
def remove_template(template_id):
    with database() as conn, conn:
        cursor = conn.execute(
            "DELETE FROM art_templates WHERE id = ? AND user_id = ?", (template_id, get_jwt_identity())
        )
        if not cursor.rowcount:
            return jsonify(error="Template not found"), 404
    return "", 204


def render_png(template, data):
    width, height = template["width"], template["height"]
    margin = data.get("margin", 24)
    size = data.get("size", 48)
    x = data.get("x", width // 2)
    y = data.get("y", margin)
    text = data.get("text")
    align = data.get("align", "center")
    if not isinstance(text, str) or not 1 <= len(text) <= 1000 or text.count("\n") > 15:
        raise ValueError("Provide text of at most 1000 characters and 16 lines")
    if not all(type(n) is int for n in (x, y, margin, size)) or not 6 <= size <= 256:
        raise ValueError("Invalid position, margin or font size")
    if not 0 <= margin < min(width, height) / 2 or not 0 <= x < width or not 0 <= y < height:
        raise ValueError("Position and margin must fit within the canvas")
    if align not in ("left", "center", "right"):
        raise ValueError("Invalid alignment")

    canvas = Image.new("RGB", (width, height), "#20162c")
    if template["background"]:
        with Image.open(BytesIO(template["background"]), formats=["PNG", "JPEG"]) as source:
            layer = source.convert("RGBA")
            canvas.paste(layer, mask=layer.getchannel("A"))
    draw = ImageDraw.Draw(canvas)
    font = load_font(template["font"], size)
    anchor = {"left": "la", "center": "ma", "right": "ra"}[align]
    left, top, right, bottom = draw.multiline_textbbox((x, y), text, font=font, anchor=anchor, align=align)
    if left < margin or top < margin or right > width - margin or bottom > height - margin:
        raise ValueError("Text does not fit inside the safe area")
    draw.multiline_text((x, y), text, fill="white", font=font, anchor=anchor, align=align)
    output = BytesIO()
    canvas.save(output, format="PNG")
    output.seek(0)
    return output


@blueprint.post("/templates/<int:template_id>/render")
@jwt_required()
def render_template(template_id):
    with database() as conn:
        template = conn.execute(
            "SELECT * FROM art_templates WHERE id = ? AND user_id = ?", (template_id, get_jwt_identity())
        ).fetchone()
    if template is None:
        return jsonify(error="Template not found"), 404
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Expected render settings"), 400
    try:
        return send_file(render_png(template, data), mimetype="image/png", max_age=0)
    except (ValueError, OSError) as error:
        return jsonify(error=str(error)), 400
