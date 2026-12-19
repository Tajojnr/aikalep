import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

try:
    cursor.execute("""
    ALTER TABLE teachers
    ADD COLUMN teacher_code TEXT
    """)
    print("teacher_code column added.")
except:
    print("teacher_code already exists.")

conn.commit()
conn.close()