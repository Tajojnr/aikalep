# check_teachers_data.py

import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM teachers")

for row in cursor.fetchall():
    print(row)

conn.close()