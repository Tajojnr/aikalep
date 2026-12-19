import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# ================= LESSON STORY =================

cursor.execute("""

CREATE TABLE IF NOT EXISTS lesson_story(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    english_story TEXT,

    kanuri_story TEXT,

    moral_lesson_english TEXT,

    moral_lesson_kanuri TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(lesson_id)
    REFERENCES lessons(id)

)

""")

# ================= LESSON PICTURES =================

cursor.execute("""

CREATE TABLE IF NOT EXISTS lesson_pictures(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    image_path TEXT,

    caption_english TEXT,

    caption_kanuri TEXT,

    FOREIGN KEY(lesson_id)
    REFERENCES lessons(id)

)

""")

# ================= LESSON VOCABULARY =================

cursor.execute("""

CREATE TABLE IF NOT EXISTS lesson_vocabulary(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    english_word TEXT,

    kanuri_word TEXT,

    image_path TEXT,

    audio_path TEXT,

    FOREIGN KEY(lesson_id)
    REFERENCES lessons(id)

)

""")

# ================= LESSON SENTENCES =================

cursor.execute("""

CREATE TABLE IF NOT EXISTS lesson_sentences(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    english_sentence TEXT,

    kanuri_sentence TEXT,

    audio_path TEXT,

    FOREIGN KEY(lesson_id)
    REFERENCES lessons(id)

)

""")

# ================= LESSON AUDIO =================

cursor.execute("""

CREATE TABLE IF NOT EXISTS lesson_audio(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    title TEXT,

    audio_path TEXT,

    audio_language TEXT,

    FOREIGN KEY(lesson_id)
    REFERENCES lessons(id)

)

""")

# ================= LESSON QUIZZES =================

cursor.execute("""

CREATE TABLE IF NOT EXISTS lesson_quizzes(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    question TEXT,

    option_a TEXT,

    option_b TEXT,

    option_c TEXT,

    option_d TEXT,

    correct_answer TEXT,

    FOREIGN KEY(lesson_id)
    REFERENCES lessons(id)

)

""")

conn.commit()

conn.close()

print("Ã¢Å“â€¦ Lesson content tables created successfully.")