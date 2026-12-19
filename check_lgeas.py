import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

print("=== LGEAS TABLE STRUCTURE ===")

cursor.execute("PRAGMA table_info(lgeas)")

for row in cursor.fetchall():
    print(row)

print("\n=== FIRST 10 LGEAS ===")

cursor.execute("""
SELECT *
FROM lgeas
LIMIT 10
""")

for row in cursor.fetchall():
    print(row)

conn.close()