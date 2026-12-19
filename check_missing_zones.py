import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
SELECT lgea_name, senatorial_zone
FROM lgeas
ORDER BY lgea_name
""")

for name, zone in cursor.fetchall():
    if zone is None:
        print(name)

conn.close()