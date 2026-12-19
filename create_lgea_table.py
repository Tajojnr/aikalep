import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS lgas (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lga_name TEXT NOT NULL UNIQUE,

    lga_code TEXT UNIQUE,

    senatorial_zone TEXT,

    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()
conn.close()

print("LGA table created successfully.")