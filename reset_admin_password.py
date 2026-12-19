import os
import getpass
import sqlite3
from werkzeug.security import generate_password_hash

new_password = os.getenv("ADMIN_PASSWORD")
if not new_password:
    new_password = getpass.getpass("New administrator password: ")

if len(new_password) < 12:
    raise SystemExit("Administrator password must be at least 12 characters.")

conn = sqlite3.connect("school.db")
cursor = conn.cursor()
password_hash = generate_password_hash(new_password)

cursor.execute(
    "UPDATE users SET password=? WHERE username='admin'",
    (password_hash,)
)

conn.commit()
print("Admin password reset successfully.")
conn.close()