# ================= LESSONS =================

@app.route("/lessons")
def lessons():

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    selected_class = request.args.get("class_level")

    if selected_class:

        cursor.execute("""
        SELECT *
        FROM lessons
        WHERE class_level=?
        ORDER BY lesson_order
        """, (selected_class,))

    else:

        cursor.execute("""
        SELECT *
        FROM lessons
        ORDER BY class_level, lesson_order
        """)

    lessons = cursor.fetchall()

    conn.close()

    return render_template(
        "lessons.html",
        lessons=lessons,
        selected_class=selected_class
    )
# ================= CLASS LESSONS =================

@app.route("/lessons/<class_level>")
def class_lessons(class_level):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM lessons
        WHERE class_level=?
        ORDER BY lesson_order
    """, (class_level,))

    lessons = cursor.fetchall()

    conn.close()

    return render_template(
        "class_lessons.html",
        class_level=class_level,
        lessons=lessons
    )

# ================= ADD LESSON =================

@app.route("/add_lesson/<class_level>", methods=["GET", "POST"])
def add_lesson(class_level):

    conn = sqlite3.connect("school.db")
    cursor = conn.cursor()

    if request.method == "POST":

        lesson_order = request.form["lesson_order"]
        lesson_title = request.form["lesson_title"]
        lesson_objective = request.form["lesson_objective"]

        cursor.execute("""
        INSERT INTO lessons
        (
            class_level,
            lesson_number,
            lesson_order,
            lesson_title,
            lesson_objective,
            status
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            class_level,
            lesson_order,
            lesson_order,
            lesson_title,
            lesson_objective,
            "Draft"
        ))

        conn.commit()
        conn.close()

        return redirect(f"/lessons/{class_level}")

    conn.close()

    return render_template(
        "add_lesson.html",
        class_level=class_level
    )
# ================= LESSON BUILDER =================

@app.route("/lesson/<int:lesson_id>")
def lesson_builder(lesson_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Lesson Information
    cursor.execute("""
        SELECT *
        FROM lessons
        WHERE id=?
    """, (lesson_id,))

    lesson = cursor.fetchone()

    if lesson is None:

        conn.close()

        return "Lesson not found.", 404

    # Count Pictures
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM lesson_pictures
            WHERE lesson_id=?
        """, (lesson_id,))

        picture_count = cursor.fetchone()[0]

    except:
        picture_count = 0

    # Count Vocabulary
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM lesson_vocabulary
            WHERE lesson_id=?
        """, (lesson_id,))

        vocabulary_count = cursor.fetchone()[0]

    except:
        vocabulary_count = 0

    # Count Sentences
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM lesson_sentences
            WHERE lesson_id=?
        """, (lesson_id,))

        sentence_count = cursor.fetchone()[0]

    except:
        sentence_count = 0

    # Count Audio
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM lesson_audio
            WHERE lesson_id=?
        """, (lesson_id,))

        audio_count = cursor.fetchone()[0]

    except:
        audio_count = 0

    # Count Quiz Questions
    try:
        cursor.execute("""
            SELECT COUNT(*)
            FROM lesson_quizzes
            WHERE lesson_id=?
        """, (lesson_id,))

        quiz_count = cursor.fetchone()[0]

    except:
        quiz_count = 0

    conn.close()

    return render_template(

        "lesson_builder.html",

        lesson=lesson,

        picture_count=picture_count,

        vocabulary_count=vocabulary_count,

        sentence_count=sentence_count,

        audio_count=audio_count,

        quiz_count=quiz_count

    )
# ================= PICTURE-BASED LEARNING =================

@app.route("/lesson/<int:lesson_id>/picture_learning")
def picture_learning(lesson_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get lesson information
    cursor.execute("""
        SELECT *
        FROM lessons
        WHERE id=?
    """, (lesson_id,))

    lesson = cursor.fetchone()

    if lesson is None:
        conn.close()
        return "Lesson not found.", 404

    # Get all non-deleted picture activities
    cursor.execute("""
        SELECT *
        FROM lesson_pictures
        WHERE lesson_id=?
        AND status != 'Deleted'
        ORDER BY picture_order ASC
    """, (lesson_id,))

    pictures = cursor.fetchall()

    # Statistics
    cursor.execute("""
        SELECT COUNT(*)
        FROM lesson_pictures
        WHERE lesson_id=?
        AND status != 'Deleted'
    """, (lesson_id,))

    total_pictures = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "picture_learning.html",
        lesson=lesson,
        pictures=pictures,
        total_pictures=total_pictures
    )
# ================= ADD PICTURE ACTIVITY =================

@app.route("/add_picture/<int:lesson_id>", methods=["GET", "POST"])
def add_picture(lesson_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Get Lesson
    cursor.execute("""
        SELECT *
        FROM lessons
        WHERE id=?
    """, (lesson_id,))

    lesson = cursor.fetchone()

    if lesson is None:
        conn.close()
        return "Lesson not found.", 404

    if request.method == "POST":

        # -----------------------------
        # Picture Upload
        # -----------------------------
        picture = request.files.get("picture")

        image_path = ""

        if picture and picture.filename != "":

            picture_name = (
                str(uuid.uuid4()) + "_" +
                secure_filename(picture.filename)
            )

            picture_folder = os.path.join(
                "static",
                "uploads",
                "pictures"
            )

            os.makedirs(picture_folder, exist_ok=True)

            picture.save(
                os.path.join(
                    picture_folder,
                    picture_name
                )
            )

            image_path = f"static/uploads/pictures/{picture_name}"

        # -----------------------------
        # English Audio Upload
        # -----------------------------
        english_audio_file = request.files.get("english_audio")

        english_audio = ""

        if english_audio_file and english_audio_file.filename != "":

            english_name = (
                str(uuid.uuid4()) + "_" +
                secure_filename(
                    english_audio_file.filename
                )
            )

            english_folder = os.path.join(
                "static",
                "uploads",
                "english_audio"
            )

            os.makedirs(english_folder, exist_ok=True)

            english_audio_file.save(
                os.path.join(
                    english_folder,
                    english_name
                )
            )

            english_audio = (
                f"static/uploads/english_audio/{english_name}"
            )

        # -----------------------------
        # Kanuri Audio Upload
        # -----------------------------
        kanuri_audio_file = request.files.get("kanuri_audio")

        kanuri_audio = ""

        if kanuri_audio_file and kanuri_audio_file.filename != "":

            kanuri_name = (
                str(uuid.uuid4()) + "_" +
                secure_filename(
                    kanuri_audio_file.filename
                )
            )

            kanuri_folder = os.path.join(
                "static",
                "uploads",
                "kanuri_audio"
            )

            os.makedirs(kanuri_folder, exist_ok=True)

            kanuri_audio_file.save(
                os.path.join(
                    kanuri_folder,
                    kanuri_name
                )
            )

            kanuri_audio = (
                f"static/uploads/kanuri_audio/{kanuri_name}"
            )

        # -----------------------------
        # Automatic Picture Order
        # -----------------------------
        cursor.execute("""
            SELECT COALESCE(MAX(picture_order),0)+1
            FROM lesson_pictures
            WHERE lesson_id=?
        """, (lesson_id,))

        picture_order = cursor.fetchone()[0]

        # -----------------------------
        # Other Form Data
        # -----------------------------
        caption_english = request.form["caption_english"]

        caption_kanuri = request.form["caption_kanuri"]

        description = request.form["description"]

        # -----------------------------
        # Save to Database
        # -----------------------------
        cursor.execute("""

            INSERT INTO lesson_pictures(

                lesson_id,
                image_path,
                caption_english,
                caption_kanuri,
                english_audio,
                kanuri_audio,
                picture_order,
                description,
                status

            )

            VALUES(?,?,?,?,?,?,?,?,?)

        """,

        (

            lesson_id,
            image_path,
            caption_english,
            caption_kanuri,
            english_audio,
            kanuri_audio,
            picture_order,
            description,
            "Active"

        ))

        conn.commit()
        conn.close()

        return redirect(
            f"/lesson/{lesson_id}/picture_learning"
        )

    conn.close()

    return render_template(

        "add_picture.html",

        lesson=lesson

    )
# ================= EDIT PICTURE ACTIVITY =================

@app.route("/edit_picture/<int:picture_id>", methods=["GET", "POST"])
def edit_picture(picture_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM lesson_pictures
        WHERE id=?
    """, (picture_id,))

    picture = cursor.fetchone()

    if picture is None:
        conn.close()
        return "Picture activity not found.", 404

    if request.method == "POST":

        caption_english = request.form["caption_english"]

        caption_kanuri = request.form["caption_kanuri"]

        description = request.form["description"]

        status = request.form["status"]

        cursor.execute("""

        UPDATE lesson_pictures

        SET

            caption_english=?,
            caption_kanuri=?,
            description=?,
            status=?

        WHERE id=?

        """,

        (

            caption_english,
            caption_kanuri,
            description,
            status,
            picture_id

        ))

        conn.commit()

        lesson_id = picture["lesson_id"]

        conn.close()

        return redirect(
            f"/lesson/{lesson_id}/picture_learning"
        )

    conn.close()

    return render_template(

        "edit_picture.html",

        picture=picture

    )

# ================= DELETE PICTURE ACTIVITY =================

@app.route("/delete_picture/<int:picture_id>")
def delete_picture(picture_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM lesson_pictures
        WHERE id=?
    """, (picture_id,))

    picture = cursor.fetchone()

    if picture is None:
        conn.close()
        return "Picture activity not found.", 404

    lesson_id = picture["lesson_id"]

    # Soft Delete
    cursor.execute("""
        UPDATE lesson_pictures
        SET status='Deleted'
        WHERE id=?
    """, (picture_id,))

    conn.commit()
    conn.close()

    return redirect(
        f"/lesson/{lesson_id}/picture_learning"
    )
# ================= CLASSROOM PRESENTATION =================

@app.route("/classroom_picture/<int:lesson_id>")
def classroom_picture(lesson_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Lesson
    cursor.execute("""
        SELECT *
        FROM lessons
        WHERE id=?
    """, (lesson_id,))

    lesson = cursor.fetchone()

    if lesson is None:
        conn.close()
        return "Lesson not found.", 404

    # Get all active pictures
    cursor.execute("""
        SELECT *
        FROM lesson_pictures
        WHERE lesson_id=?
        AND status='Active'
        ORDER BY picture_order
    """, (lesson_id,))

    pictures = cursor.fetchall()

    conn.close()

    return render_template(
        "classroom_picture.html",
        lesson=lesson,
        pictures=pictures
    )
# ================= ENGLISH | KANURI LESSON =================

@app.route("/lesson/<int:lesson_id>/english_lesson")
def english_lesson(lesson_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Lesson Information
    cursor.execute("""
        SELECT *
        FROM lessons
        WHERE id=?
    """, (lesson_id,))

    lesson = cursor.fetchone()

    if lesson is None:
        conn.close()
        return "Lesson not found.", 404

    # Lesson Content
    cursor.execute("""
        SELECT *
        FROM lesson_contents
        WHERE lesson_id=?
    """, (lesson_id,))

    lesson_content = cursor.fetchone()

    conn.close()

    return render_template(
        "english_lesson.html",
        lesson=lesson,
        lesson_content=lesson_content
    )

