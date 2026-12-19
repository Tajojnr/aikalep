import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM schools")

conn.commit()

print("All schools deleted successfully.")

conn.close()