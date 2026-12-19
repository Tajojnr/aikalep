import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(results)")

columns = cursor.fetchall()

for column in columns:
    print(column)

conn.close()