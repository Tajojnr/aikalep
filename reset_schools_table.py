# reset_schools_table.py

import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS schools")

cursor.execute("""
CREATE TABLE schools (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_name TEXT NOT NULL,

    school_code TEXT UNIQUE,

    lga TEXT,

    head_teacher TEXT,

    phone TEXT,

    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()

conn.close()

print("Schools table recreated successfully.")