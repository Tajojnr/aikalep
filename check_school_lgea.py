import sqlite3

conn = sqlite3.connect("school.db")
conn.row_factory = sqlite3.Row

cursor = conn.cursor()

cursor.execute("""
    SELECT
        schools.id,
        schools.school_code,
        schools.school_name,
        schools.lgea_id,
        lgeas.lgea_name,
        lgeas.lgea_code
    FROM schools
    LEFT JOIN lgeas
        ON schools.lgea_id = lgeas.id
    ORDER BY schools.school_name
""")

rows = cursor.fetchall()

print("=" * 80)
print(" SCHOOL Ã¢â€ â€™ LGEA LINK CHECK")
print("=" * 80)

for row in rows:

    print(
        f"{row['school_code']} | "
        f"{row['school_name']} | "
        f"lgea_id={row['lgea_id']} | "
        f"LGEA={row['lgea_name']}"
    )

print("=" * 80)

cursor.execute("""
    SELECT COUNT(*)
    FROM schools
""")

print(
    "Total schools:",
    cursor.fetchone()[0]
)

cursor.execute("""
    SELECT COUNT(*)
    FROM schools
    WHERE lgea_id IS NULL
""")

print(
    "Schools with NULL LGEA:",
    cursor.fetchone()[0]
)

cursor.execute("""
    SELECT COUNT(*)
    FROM schools
    WHERE lgea_id IS NOT NULL
""")

print(
    "Schools with LGEA ID:",
    cursor.fetchone()[0]
)

conn.close()