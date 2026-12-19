# reset_teachers_table.py

import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("DROP TABLE IF EXISTS teachers")

cursor.execute("""
CREATE TABLE teachers (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    full_name TEXT NOT NULL,

    gender TEXT,

    phone TEXT,

    qualification TEXT,

    class_assigned TEXT,

    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()
conn.close()

print("Teachers table recreated successfully.")