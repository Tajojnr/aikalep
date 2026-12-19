# check_schools_structure.py

import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(schools)")

for row in cursor.fetchall():
    print(row)

conn.close()