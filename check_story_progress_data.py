import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM story_progress")

for row in cursor.fetchall():
    print(row)

conn.close()