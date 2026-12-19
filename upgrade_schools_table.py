import sqlite3

conn = sqlite3.connect("school.db")

cursor = conn.cursor()

columns = [

    ("functional", "TEXT DEFAULT 'Yes'"),

    ("idp_occupied", "TEXT DEFAULT 'No'"),

    ("military_occupied", "TEXT DEFAULT 'No'"),

    ("remarks", "TEXT")

]

for column, definition in columns:

    try:

        cursor.execute(f"""

        ALTER TABLE schools

        ADD COLUMN {column} {definition}

        """)

        print(f"{column} added.")

    except:

        print(f"{column} already exists.")

conn.commit()

conn.close()

print("Schools table upgraded successfully.")