import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

try:
    cursor.execute("""
        ALTER TABLE schools
        ADD COLUMN status TEXT DEFAULT 'Active'
    """)

    conn.commit()

    print("Status column added successfully.")

except Exception as e:

    print(e)

conn.close()