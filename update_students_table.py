import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# -----------------------------------
# Get existing columns
# -----------------------------------

cursor.execute("PRAGMA table_info(students)")
existing_columns = [column[1] for column in cursor.fetchall()]

# -----------------------------------
# Columns to add
# -----------------------------------

columns = [

    ("admission_number", "TEXT"),
    ("date_of_birth", "TEXT"),
    ("parent_name", "TEXT"),
    ("parent_phone", "TEXT"),
    ("status", "TEXT DEFAULT 'Active'"),
    ("date_registered", "TEXT")

]

print("\n===== Updating Students Table =====\n")

for column_name, column_type in columns:

    if column_name in existing_columns:

        print(f"Ã¢Å“â€œ {column_name} already exists")

    else:

        try:

            cursor.execute(f"""
                ALTER TABLE students
                ADD COLUMN {column_name} {column_type}
            """)

            print(f"Ã¢Å“â€œ Added {column_name}")

        except Exception as e:

            print(f"Ã¢ÂÅ’ Failed to add {column_name}")
            print(e)

conn.commit()

print("\n===== FINAL TABLE STRUCTURE =====\n")

cursor.execute("PRAGMA table_info(students)")

for row in cursor.fetchall():

    print(row)

conn.close()

print("\nStudents table updated successfully.")