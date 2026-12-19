import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS lessons (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    class_level TEXT NOT NULL,

    lesson_number INTEGER NOT NULL,

    lesson_order INTEGER NOT NULL,

    lesson_title TEXT NOT NULL,

    lesson_objective TEXT,

    status TEXT DEFAULT 'Draft',

    is_active INTEGER DEFAULT 1,

    published_by TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()
conn.close()

print("Ã¢Å“â€¦ Lessons table created successfully.")