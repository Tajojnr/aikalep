import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

print("Upgrading lesson_items table...")

# ----------------------------------------------------
# Rename old table
# ----------------------------------------------------

cursor.execute("""
ALTER TABLE lesson_items
RENAME TO lesson_items_old
""")

# ----------------------------------------------------
# Create new table
# ----------------------------------------------------

cursor.execute("""

CREATE TABLE lesson_items(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    section_id INTEGER NOT NULL,

    item_order INTEGER NOT NULL,

    item_type TEXT NOT NULL
        CHECK(item_type IN(

            'OBJECTIVES',

            'ALPHABET',

            'LETTER',

            'NUMBER',

            'COLOUR',

            'SHAPE',

            'GREETING',

            'VOCABULARY',

            'SENTENCE',

            'CONVERSATION',

            'MINI_STORY',

            'READING',

            'TRANSLATION',

            'GRAMMAR',

            'ACTIVITY',

            'EXERCISE',

            'QUIZ',

            'HOMEWORK',

            'SUMMARY'

        )),

    english_text TEXT,

    kanuri_text TEXT,

    pronunciation TEXT,

    media_id INTEGER,

    notes TEXT,

    display_seconds INTEGER DEFAULT 0,

    is_active INTEGER DEFAULT 1,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(section_id)
        REFERENCES lesson_sections(id)
        ON DELETE CASCADE,

    FOREIGN KEY(media_id)
        REFERENCES media_library(id)

)

""")

# ----------------------------------------------------
# Copy old data
# ----------------------------------------------------

cursor.execute("""

INSERT INTO lesson_items(

    id,
    section_id,
    item_order,
    item_type,
    english_text,
    kanuri_text,
    pronunciation,
    media_id,
    notes,
    display_seconds,
    is_active,
    created_at

)

SELECT

    id,
    section_id,
    item_order,

    CASE

        WHEN item_type='WORD'
            THEN 'VOCABULARY'

        WHEN item_type='PARAGRAPH'
            THEN 'READING'

        ELSE item_type

    END,

    english_text,
    kanuri_text,
    pronunciation,
    media_id,
    notes,
    display_seconds,
    is_active,
    created_at

FROM lesson_items_old

""")

# ----------------------------------------------------
# Drop old table
# ----------------------------------------------------

cursor.execute("""

DROP TABLE lesson_items_old

""")

conn.commit()

print("lesson_items upgraded successfully.")

conn.close()