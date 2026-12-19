import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

try:
    cursor.execute("""
    ALTER TABLE users
    ADD COLUMN lgea_id INTEGER
    """)
    print("Ã¢Å“â€œ lgea_id added")
except Exception:
    print("lgea_id already exists")

try:
    cursor.execute("""
    ALTER TABLE users
    ADD COLUMN school_id INTEGER
    """)
    print("Ã¢Å“â€œ school_id added")
except Exception:
    print("school_id already exists")

try:
    cursor.execute("""
    ALTER TABLE users
    ADD COLUMN teacher_id INTEGER
    """)
    print("Ã¢Å“â€œ teacher_id added")
except Exception:
    print("teacher_id already exists")

conn.commit()
conn.close()

print("Users table upgraded successfully.")