import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
SELECT id,name,class_level,school_id,gender,age
FROM students
""")

for row in cursor.fetchall():
    print(row)

conn.close()