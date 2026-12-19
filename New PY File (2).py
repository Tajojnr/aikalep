# ==========================================================
# ADD VOCABULARY
# ==========================================================

@app.route(
    "/add_vocabulary/<int:section_id>",
    methods=["GET", "POST"]
)
@role_required("SUBEB","HEADTEACHER","TEACHER")
def add_vocabulary(section_id):

    conn = sqlite3.connect("school.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # ======================================================
    # LOAD SECTION + LESSON
    # ======================================================

    cursor.execute("""

        SELECT

            ls.*,

            o.id AS lesson_id,
            o.english_title,
            o.kanuri_title,
            o.status,

            s.week_number,

            c.class_name,
            c.stage,

            sub.subject_name

        FROM lesson_sections ls

        JOIN official_lessons o
            ON ls.official_lesson_id=o.id

        JOIN scheme_of_work s
            ON o.scheme_id=s.id

        JOIN class_levels c
            ON s.class_level_id=c.id

        JOIN subjects sub
            ON s.subject_id=sub.id

        WHERE ls.id=?

    """,(section_id,))

    lesson=cursor.fetchone()

    if lesson is None:

        conn.close()

        flash("Vocabulary section not found.","danger")

        return redirect("/official_lessons")

    # ======================================================
    # SAVE
    # ======================================================

    if request.method=="POST":

        english=request.form["english_text"].strip()

        kanuri=request.form["kanuri_text"].strip()

        pronunciation=request.form.get(
            "pronunciation",""
        ).strip()

        example=request.form.get(
            "example_sentence",""
        ).strip()

        media_id=None

        image=request.files.get("image")

        audio=request.files.get("audio")

        if image and image.filename:

            media_id=upload_media(

                image,

                "Image",

                uploaded_by=session["user_id"],

                title=english,

                language="Bilingual"

            )

        elif audio and audio.filename:

            media_id=upload_media(

                audio,

                "Audio",

                uploaded_by=session["user_id"],

                title=english,

                language="Kanuri"

            )

        cursor.execute("""

            SELECT

                COALESCE(MAX(item_order),0)+1

            FROM lesson_items

            WHERE section_id=?

        """,(section_id,))

        item_order=cursor.fetchone()[0]

        cursor.execute("""

            INSERT INTO lesson_items(

                section_id,

                item_order,

                item_type,

                english_text,

                kanuri_text,

                pronunciation,

                media_id,

                notes

            )

            VALUES(

                ?,?,?,?,?,?,?,?

            )

        """,(

            section_id,

            item_order,

            "VOCABULARY",

            english,

            kanuri,

            pronunciation,

            media_id,

            example

        ))

        conn.commit()

        conn.close()

        flash(

            "Vocabulary added successfully.",

            "success"

        )

        return redirect(

            f"/vocabulary_studio/{section_id}"

        )

    conn.close()

    return render_template(

        "vocabulary/vocabulary_form.html",

        lesson=lesson,

        section_id=section_id,

        vocabulary=None

    )
