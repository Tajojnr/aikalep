import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS schools(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_name TEXT NOT NULL,

    school_code TEXT UNIQUE,

    lga TEXT,

    principal TEXT,

    phone TEXT,

    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

conn.commit()
conn.close()

print("Schools table created successfully")