import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM lgeas")

conn.commit()
conn.close()

print("All LGEAs deleted successfully.")