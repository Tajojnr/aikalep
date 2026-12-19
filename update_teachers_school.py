import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
ALTER TABLE teachers
ADD COLUMN school_id INTEGER
""")

conn.commit()
conn.close()

print("school_id column added to teachers.")