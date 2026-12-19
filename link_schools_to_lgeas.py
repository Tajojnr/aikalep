import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# Get all LGEAs
cursor.execute("""
SELECT id, lgea_name
FROM lgeas
""")

lgeas = cursor.fetchall()

updated = 0

for lgea_id, lgea_name in lgeas:

    cursor.execute("""

        UPDATE schools

        SET lgea_id=?

        WHERE lga=?

    """, (lgea_id, lgea_name))

    updated += cursor.rowcount

conn.commit()
conn.close()

print(f"{updated} schools linked successfully.")