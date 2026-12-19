import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS story_progress (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    story_id INTEGER,
    status TEXT,
    date_completed TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(student_id) REFERENCES students(id),
    FOREIGN KEY(story_id) REFERENCES stories(id)
)
""")

conn.commit()
conn.close()

print("Story Progress Table Created Successfully")