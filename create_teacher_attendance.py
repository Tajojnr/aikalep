import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS teacher_attendance (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_id INTEGER,

    attendance_date DATE,

    status TEXT,

    FOREIGN KEY(teacher_id)
    REFERENCES teachers(id)

)
""")

conn.commit()
conn.close()

print("Teacher Attendance Table Created Successfully")