import sqlite3

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# Delete old table if it exists
cursor.execute("DROP TABLE IF EXISTS lgas")

# Create new LGEA table
cursor.execute("""
CREATE TABLE lgeas (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lgea_name TEXT NOT NULL UNIQUE,

    lgea_code TEXT UNIQUE,

    senatorial_zone TEXT,

    date_created TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

conn.commit()
conn.close()

print("LGEA table created successfully.")