import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

try:

    cursor.execute("""
    ALTER TABLE schools
    ADD COLUMN lgea_id INTEGER
    """)

    print("LGEA ID column added successfully.")

except Exception as e:

    print(e)

conn.commit()
conn.close()