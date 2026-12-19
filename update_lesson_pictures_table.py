import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

print("===== Updating lesson_pictures table =====")

cursor.execute("PRAGMA table_info(lesson_pictures)")
columns = [column[1] for column in cursor.fetchall()]

new_columns = [

    ("english_audio", "TEXT"),
    ("kanuri_audio", "TEXT"),
    ("picture_order", "INTEGER DEFAULT 1"),
    ("description", "TEXT"),
    ("status", "TEXT DEFAULT 'Active'")

]

for column_name, column_type in new_columns:

    if column_name not in columns:

        cursor.execute(f"""
        ALTER TABLE lesson_pictures
        ADD COLUMN {column_name} {column_type}
        """)

        print(f"Ã¢Å“â€œ Added {column_name}")

    else:

        print(f"Ã¢â‚¬Â¢ {column_name} already exists")

conn.commit()

print("\n===== FINAL TABLE =====")

cursor.execute("PRAGMA table_info(lesson_pictures)")

for row in cursor.fetchall():

    print(row)

conn.close()

print("\nPicture-Based Learning table updated successfully.")