import os
import sqlite3
from datetime import datetime
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(
    os.getenv("AI_KAELP_DB", os.path.join(BASE_DIR, "school.db"))
)


# ==========================================================
# DATABASE CONNECTION
# ==========================================================

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    return conn


# ==========================================================
# GENERATE MEDIA CODE
# ==========================================================

def generate_media_code(media_type):

    conn = get_connection()
    cursor = conn.cursor()

    prefixes = {

        "Image": "IMG",
        "Audio": "AUD",
        "Video": "VID",
        "Document": "DOC"

    }

    prefix = prefixes.get(media_type, "MED")

    cursor.execute("""

        SELECT COUNT(*)

        FROM media_library

        WHERE media_type = ?

    """, (media_type,))

    total = cursor.fetchone()[0] + 1

    conn.close()

    return f"{prefix}{total:06d}"


# ==========================================================
# UPLOAD MEDIA
# ==========================================================

def upload_media(

    file,

    media_type,

    uploaded_by=None,

    title=None,

    language="English"

):

    if file is None:

        return None

    if file.filename == "":

        return None

    filename = secure_filename(file.filename)

    extension = filename.split(".")[-1].lower()

    folders = {

        "Image":"static/uploads/images",

        "Audio":"static/uploads/audio",

        "Video":"static/uploads/video",

        "Document":"static/uploads/documents"

    }

    folder = folders.get(media_type)

    os.makedirs(folder, exist_ok=True)

    media_code = generate_media_code(media_type)

    saved_name = f"{media_code}.{extension}"

    filepath = os.path.join(folder, saved_name)

    file.save(filepath)

    if title is None:

        title = os.path.splitext(filename)[0]

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        INSERT INTO media_library(

            media_code,

            title,

            media_type,

            language,

            file_path,

            uploaded_by

        )

        VALUES(?,?,?,?,?,?)

    """,(

        media_code,

        title,

        media_type,

        language,

        filepath,

        uploaded_by

    ))

    media_id = cursor.lastrowid

    conn.commit()

    conn.close()

    return media_id


# ==========================================================
# GET MEDIA
# ==========================================================

def get_media(media_id):

    conn = get_connection()

    cursor = conn.cursor()

    cursor.execute("""

        SELECT *

        FROM media_library

        WHERE id=?

    """,(media_id,))

    media = cursor.fetchone()

    conn.close()

    return media