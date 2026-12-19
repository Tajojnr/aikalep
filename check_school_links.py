import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
SELECT
    school_name,
    lga,
    lgea_id
FROM schools
LIMIT 20
""")

for row in cursor.fetchall():
    print(row)

conn.close()