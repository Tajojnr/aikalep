import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
SELECT *
FROM schools
""")

schools = cursor.fetchall()

if schools:
    print("Schools Found:\n")
    for school in schools:
        print(school)
else:
    print("No schools found.")

conn.close()