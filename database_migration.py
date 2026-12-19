import os
import shutil
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "school.db")

def column_names(cursor, table):
    return {row[1] for row in cursor.execute(
        "SELECT * FROM pragma_table_info(?)",
        (table,),
    )}

def ensure_column(cursor, table, column, definition):
    if column not in column_names(cursor, table):
        cursor.execute(
            "ALTER TABLE {} ADD COLUMN {} {}".format(table, column, definition)
        )

def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = os.path.join(
        BASE_DIR,
        "school_backup_{}.db".format(timestamp),
    )
    shutil.copy2(DB_PATH, backup_path)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.execute("BEGIN")

    # The imported schools used legacy LGEA identifiers 1-27.
    # The authoritative lgeas table uses identifiers 28-54.
    cursor.execute(
        "UPDATE schools SET lgea_id = lgea_id + 27 "
        "WHERE lgea_id BETWEEN 1 AND 27 "
        "AND EXISTS (SELECT 1 FROM lgeas WHERE lgeas.id = schools.lgea_id + 27)"
    )

    ensure_column(cursor, "pupils", "name", "TEXT")
    ensure_column(cursor, "pupils", "age", "INTEGER")
    ensure_column(cursor, "pupils", "class_level", "TEXT")
    ensure_column(cursor, "pupils", "parent_name", "TEXT")
    ensure_column(cursor, "pupils", "parent_phone", "TEXT")
    ensure_column(cursor, "pupils", "date_registered", "TEXT")

    cursor.execute(
        "UPDATE pupils SET name = fullname "
        "WHERE name IS NULL AND fullname IS NOT NULL"
    )

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS story_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pupil_id INTEGER NOT NULL,
            story_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'In Progress'
                CHECK(status IN ('In Progress','Completed')),
            completed_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(pupil_id, story_id),
            FOREIGN KEY(pupil_id) REFERENCES pupils(id),
            FOREIGN KEY(story_id) REFERENCES stories(id)
        )
    """)

    conn.commit()
    conn.close()
    print("Migration complete.")
    print("Backup:", backup_path)

if __name__ == "__main__":
    main()
