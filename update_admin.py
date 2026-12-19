import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
UPDATE users
SET
    fullname = ?,
    username = ?,
    password = ?
WHERE role = 'SUBEB'
""", (
    "Muhammad Usman Dallah",
    "usman",
    "123456"
))

conn.commit()

print("Administrator updated successfully.")

conn.close()