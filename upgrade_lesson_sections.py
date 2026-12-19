# ==========================================================
# AI-KAELP
# Upgrade lesson_sections table
# ==========================================================

import sqlite3

DB_NAME = "school.db"

conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()

print("=" * 60)
print("UPGRADING lesson_sections TABLE")
print("=" * 60)

# ----------------------------------------------------------
# Existing columns
# ----------------------------------------------------------

cursor.execute("PRAGMA table_info(lesson_sections)")
existing_columns = [row[1] for row in cursor.fetchall()]

# ----------------------------------------------------------
# Missing columns to add
# ----------------------------------------------------------

columns = [

    ("section_description", "TEXT"),

    ("learning_objective", "TEXT"),

    ("display_order", "INTEGER DEFAULT 1"),

    ("image_path", "TEXT"),

    ("audio_path", "TEXT"),

    ("is_visible", "INTEGER DEFAULT 1"),

    ("status", "TEXT DEFAULT 'Draft'"),

    ("updated_at", "TIMESTAMP")

]

# ----------------------------------------------------------
# Add missing columns
# ----------------------------------------------------------

for column_name, definition in columns:

    if column_name not in existing_columns:

        print(f"Adding column: {column_name}")

        cursor.execute(

            f"""
            ALTER TABLE lesson_sections
            ADD COLUMN {column_name} {definition}
            """

        )

    else:

        print(f"Already exists: {column_name}")

# ----------------------------------------------------------
# Update old records
# ----------------------------------------------------------

cursor.execute("""

UPDATE lesson_sections

SET

    display_order =
        COALESCE(display_order, section_order),

    status =
        COALESCE(status,'Draft'),

    is_visible =
        COALESCE(is_visible,1),

    updated_at =
        COALESCE(updated_at,CURRENT_TIMESTAMP)

""")

conn.commit()

print()
print("lesson_sections upgraded successfully.")

# ----------------------------------------------------------
# Show final structure
# ----------------------------------------------------------

print()
print("=" * 60)
print("FINAL TABLE STRUCTURE")
print("=" * 60)

cursor.execute("PRAGMA table_info(lesson_sections)")

for row in cursor.fetchall():

    print(row)

conn.close()

print()
print("DONE.")