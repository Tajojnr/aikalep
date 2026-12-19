import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

print("========== TEACHERS TABLE ==========")

cursor.execute("PRAGMA table_info(teachers)")

for row in cursor.fetchall():
    print(row)

print("\n========== STUDENTS TABLE ==========")

cursor.execute("PRAGMA table_info(students)")

for row in cursor.fetchall():
    print(row)

conn.close()