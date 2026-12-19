import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("SELECT id, fullname, username, password, role FROM users")

users = cursor.fetchall()

for user in users:
    print(user)

conn.close()