import os
import re
import shutil
import sqlite3
from datetime import date, timedelta
from pathlib import Path

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SOURCE_DB = Path(os.getenv("DEMO_SOURCE_DB", str(BASE_DIR / "school.db"))).resolve()
DEMO_DB = Path(os.getenv("DEMO_DB_PATH", str(BASE_DIR / "school_demo.db"))).resolve()
PUPILS_PER_LGEA = 400
TEACHER_COUNT = 27

MALE_NAMES = (
    "Abubakar", "Adamu", "Ali", "Bashir", "Bukar", "Danladi", "Goni",
    "Ibrahim", "Isa", "Kaka", "Musa", "Mustapha", "Sadiq", "Yusuf",
    "Zanna", "Auwal", "Haruna", "Modu", "Malam", "Umar", "Khalifa",
    "Muktar", "Nura", "Saleh", "Tahir", "Zubair",
)
FEMALE_NAMES = (
    "Aisha", "Amina", "Asabe", "Binta", "Fadima", "Fatima", "Hadiza",
    "Hauwa", "Hindatu", "Jamila", "Khadija", "Ladi", "Maryam", "Maimuna",
    "Rahma", "Rukayya", "Safiya", "Zainab", "Zulai", "Laraba", "Hajara",
    "Halima", "Martha", "Maimuna", "Nafisa", "Yagana",
)
FAMILY_NAMES = (
    "Abba", "Abdullahi", "Adamu", "Buba", "Bukarti", "Gana", "Garba",
    "Hassan", "Ibrahim", "Isa", "Kachalla", "Kawu", "Kyari", "Lawan",
    "Maina", "Malam", "Modu", "Mohammed", "Mustapha", "Saleh", "Shettima",
    "Usman", "Wakil", "Yusuf", "Zannah", "Bukar", "Dikwa", "Goni",
    "Kolo", "Umar", "Tahir", "Bashir", "Sanda", "Ali", "Suleiman",
)
QUALIFICATIONS = ("NCE", "B.Ed", "B.Sc. Ed", "PGDE", "NCE")


def env_required(name):
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Set {name} in the untracked .env file before seeding.")
    return value


def table_columns(conn, table):
    return {row["name"] for row in conn.execute(f'PRAGMA table_info("{table}")')}


def name_slug(lgea_name):
    slug = re.sub(r"[^a-z]", "", lgea_name.lower().split()[0].split("-")[0])
    if not slug:
        raise RuntimeError(f"Cannot create a login name for LGEA {lgea_name!r}.")
    return slug


def insert_pupil(conn, school_id, class_id, lgea_id, number, levels):
    gender = "Female" if number % 2 else "Male"
    first_names = FEMALE_NAMES if gender == "Female" else MALE_NAMES
    first = first_names[(number * 7 + lgea_id) % len(first_names)]
    family = FAMILY_NAMES[(number * 11 + lgea_id * 3) % len(FAMILY_NAMES)]
    fullname = f"{first} {family}"
    grade_index = (number - 1) % len(levels)
    age = 6 + grade_index + (1 if number % 12 == 0 else 0)
    year = date.today().year - age
    dob = date(year, ((number - 1) % 12) + 1, ((number - 1) % 27) + 1)

    fields = {
        "admission_number": f"DEMO-{lgea_id:02d}-{number:04d}",
        "fullname": fullname,
        "name": fullname,
        "gender": gender,
        "date_of_birth": dob.isoformat(),
        "admission_date": f"{date.today().year - 1}-09-15",
        "school_id": school_id,
        "current_class_id": class_id,
        "photo": None,
        "status": "Active",
        "age": age,
        "class_level": levels[grade_index],
        "date_registered": date.today().isoformat(),
        "parent_name": f"{FEMALE_NAMES[(number * 5) % len(FEMALE_NAMES)]} {family}",
        "parent_phone": None,
    }
    columns = table_columns(conn, "pupils")
    selected = [(key, value) for key, value in fields.items() if key in columns]
    names = ", ".join(f'"{key}"' for key, _ in selected)
    marks = ", ".join("?" for _ in selected)
    updates = ", ".join(
        f'"{key}"=excluded."{key}"'
        for key, _ in selected
        if key != "admission_number"
    )
    conn.execute(
        f"""
        INSERT INTO pupils ({names}) VALUES ({marks})
        ON CONFLICT(admission_number) DO UPDATE SET {updates}
        """,
        tuple(value for _, value in selected),
    )


def find_or_create_school(conn, lgea):
    school_code = f"DEMO-SHOWCASE-{lgea['id']}"
    conn.execute(
        """
        INSERT OR IGNORE INTO schools
        (school_code, school_name, lgea_id, school_type, address, status)
        VALUES (?, ?, ?, 'Demo Showcase Primary', 'Synthetic showcase record', 'Active')
        """,
        (school_code, f"{lgea['lgea_name']} Demo Showcase Primary School", lgea["id"]),
    )
    school = conn.execute(
        "SELECT id FROM schools WHERE school_code=?",
        (school_code,),
    ).fetchone()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS demo_seeded_schools (
            school_id INTEGER PRIMARY KEY,
            lgea_id INTEGER NOT NULL,
            FOREIGN KEY (school_id) REFERENCES schools(id)
        )
        """
    )
    conn.execute(
        "INSERT OR IGNORE INTO demo_seeded_schools (school_id, lgea_id) VALUES (?, ?)",
        (school["id"], lgea["id"]),
    )
    return school["id"]


def create_teacher(conn, lgea, school_id, number, teacher_password):
    gender = "Female" if number % 2 else "Male"
    first = (
        FEMALE_NAMES[(number * 3) % len(FEMALE_NAMES)]
        if gender == "Female"
        else MALE_NAMES[(number * 3) % len(MALE_NAMES)]
    )
    family = FAMILY_NAMES[(number * 7) % len(FAMILY_NAMES)]
    fullname = f"{first} {family}"
    username = f"teacher{number}@bosubeb.com"
    staff_number = f"DEMO-STAFF-{number:03d}"
    email = username

    conn.execute(
        """
        INSERT OR IGNORE INTO teachers
        (staff_number, fullname, gender, date_of_birth, email, qualification,
         employment_type, employment_date, school_id, status)
        VALUES (?, ?, ?, ?, ?, ?, 'Permanent', ?, ?, 'Active')
        """,
        (
            staff_number,
            fullname,
            gender,
            f"{1980 + number % 12}-04-12",
            email,
            QUALIFICATIONS[number % len(QUALIFICATIONS)],
            f"{2010 + number % 12}-09-01",
            school_id,
        ),
    )
    teacher = conn.execute(
        "SELECT id FROM teachers WHERE staff_number=?",
        (staff_number,),
    ).fetchone()
    conn.execute(
        """
        INSERT INTO users
        (fullname, username, password, role, lgea_id, school_id, teacher_id, status)
        VALUES (?, ?, ?, 'TEACHER', ?, ?, ?, 'Active')
        ON CONFLICT(username) DO UPDATE SET
            fullname=excluded.fullname, password=excluded.password,
            role=excluded.role, lgea_id=excluded.lgea_id,
            school_id=excluded.school_id, teacher_id=excluded.teacher_id,
            status='Active'
        """,
        (
            fullname,
            username,
            generate_password_hash(teacher_password),
            lgea["id"],
            school_id,
            teacher["id"],
        ),
    )
    return teacher["id"], fullname


def create_demo_classes(conn, school_id, teacher_id, session_id):
    levels = conn.execute(
        "SELECT id, class_name FROM class_levels WHERE status='Active' ORDER BY display_order"
    ).fetchall()
    streams = conn.execute(
        "SELECT id FROM streams WHERE status='Active' ORDER BY display_order LIMIT 2"
    ).fetchall()
    if len(levels) != 6 or len(streams) != 2:
        raise RuntimeError("The demo seeder requires six active primary levels and two streams.")

    result = []
    for level in levels:
        for stream in streams:
            conn.execute(
                """
                INSERT OR IGNORE INTO classes
                (school_id, academic_session_id, class_level_id, stream_id,
                 class_teacher_id, capacity, status)
                VALUES (?, ?, ?, ?, ?, 40, 'Active')
                """,
                (school_id, session_id, level["id"], stream["id"], teacher_id),
            )
            row = conn.execute(
                """
                SELECT id FROM classes
                WHERE school_id=? AND academic_session_id=?
                  AND class_level_id=? AND stream_id=?
                """,
                (school_id, session_id, level["id"], stream["id"]),
            ).fetchone()
            result.append((row["id"], level["class_name"]))
    return result


def seed_sample_workflows(conn, teacher_rows):
    already_seeded = conn.execute(
        "SELECT value FROM demo_seed_meta WHERE key='workflow_samples'"
    ).fetchone()
    if already_seeded:
        return

    today = date.today()
    conn.execute(
        """
        INSERT INTO teacher_leave
        (teacher_id, school_id, leave_type, start_date, end_date, reason, status, remarks)
        VALUES (?, ?, 'Sick', ?, ?, ?, 'Pending', NULL)
        """,
        (
            teacher_rows[0]["id"],
            teacher_rows[0]["school_id"],
            (today + timedelta(days=4)).isoformat(),
            (today + timedelta(days=6)).isoformat(),
            "Synthetic demo request: recovery from a seasonal illness.",
        ),
    )
    conn.execute(
        """
        INSERT INTO teacher_leave
        (teacher_id, school_id, leave_type, start_date, end_date, reason, status)
        VALUES (?, ?, 'Maternity', ?, ?, ?, 'Pending')
        """,
        (
            teacher_rows[1]["id"],
            teacher_rows[1]["school_id"],
            (today + timedelta(days=14)).isoformat(),
            (today + timedelta(days=70)).isoformat(),
            "Synthetic demo request: planned maternity leave.",
        ),
    )

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS school_issue_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            school_id INTEGER NOT NULL,
            reporter_user_id INTEGER,
            reporter_name TEXT NOT NULL,
            category TEXT NOT NULL,
            severity TEXT NOT NULL,
            title TEXT NOT NULL,
            details TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT,
            FOREIGN KEY (school_id) REFERENCES schools(id),
            FOREIGN KEY (reporter_user_id) REFERENCES users(id)
        )
        """
    )
    sample_reports = (
        (
            teacher_rows[0]["school_id"],
            "Headteacher Amina Bukar (synthetic)",
            "Facilities",
            "High",
            "Two classroom windows need repair",
            "A recent storm damaged two window frames. Please assess the rooms before the next rainy period.",
        ),
        (
            teacher_rows[1]["school_id"],
            "Headteacher Ibrahim Goni (synthetic)",
            "Learning materials",
            "Medium",
            "Request for additional reading books",
            "The P3 reading corner has fewer books than the current class size requires.",
        ),
        (
            teacher_rows[2]["school_id"],
            "Headteacher Fatima Kyari (synthetic)",
            "Water and sanitation",
            "Urgent",
            "School water point requires inspection",
            "The handwashing tap is not working consistently and needs a maintenance visit.",
        ),
    )
    conn.executemany(
        """
        INSERT INTO school_issue_reports
        (school_id, reporter_name, category, severity, title, details)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        sample_reports,
    )
    conn.execute(
        "INSERT INTO demo_seed_meta (key, value) VALUES ('workflow_samples', 'seeded')"
    )


def seed_demo():
    if SOURCE_DB == DEMO_DB:
        raise RuntimeError("The demo database path must not be the source school database.")
    if not SOURCE_DB.is_file():
        raise FileNotFoundError(f"Source database not found: {SOURCE_DB}")

    teacher_suffix = env_required("DEMO_PASSWORD_SUFFIX")
    master_password = env_required("DEMO_MASTER_PASSWORD")
    DEMO_DB.parent.mkdir(parents=True, exist_ok=True)

    created_copy = False
    if not DEMO_DB.exists():
        shutil.copy2(SOURCE_DB, DEMO_DB)
        created_copy = True

    conn = sqlite3.connect(str(DEMO_DB))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        existing_marker = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='demo_seed_meta'"
        ).fetchone()
        if existing_marker is None and not created_copy:
            raise RuntimeError(
                "The target database already exists and is not a seeded demo DB. "
                "Choose a new DEMO_DB_PATH; the existing file was left unchanged."
            )

        conn.execute(
            "CREATE TABLE IF NOT EXISTS demo_seed_meta (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        seeded_dataset = conn.execute(
            "SELECT 1 FROM demo_seed_meta WHERE key='dataset' LIMIT 1"
        ).fetchone()
        if seeded_dataset:
            conn.rollback()
            print(f"Demo data already initialized in {DEMO_DB}. Reapplying account hashes.")

        if seeded_dataset:
            unexpected_users = conn.execute(
                "SELECT username FROM users WHERE username <> 'admin' "
                "AND username NOT LIKE '%@bosubeb.com' "
                "AND username <> 'bosubeb@gmail.com' "
                "AND username <> 'disabled-legacy-admin'"
            ).fetchall()
        else:
            unexpected_users = conn.execute(
                "SELECT username FROM users WHERE username <> 'admin'"
            ).fetchall()
        if unexpected_users:
            raise RuntimeError(
                "The copied database contains user accounts outside the demo naming "
                "scheme. Refusing to copy or expose them in the demo database."
            )

        conn.execute(
            """
            UPDATE users
            SET username='disabled-legacy-admin', fullname='Disabled legacy account',
                status='Inactive'
            WHERE username='admin'
            """
        )

        lgeas = conn.execute(
            "SELECT id, lgea_name FROM lgeas ORDER BY id"
        ).fetchall()
        if len(lgeas) != 27:
            raise RuntimeError(f"Expected 27 LGEAs in source DB, found {len(lgeas)}.")
        source_school_records = conn.execute(
            "SELECT COUNT(*) FROM schools"
        ).fetchone()[0]
        if seeded_dataset:
            has_seeded_schools = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' "
                "AND name='demo_seeded_schools'"
            ).fetchone()
            if has_seeded_schools:
                source_school_records -= conn.execute(
                    "SELECT COUNT(*) FROM demo_seeded_schools"
                ).fetchone()[0]
        if conn.execute("SELECT COUNT(*) FROM users WHERE role='TEACHER'").fetchone()[0] > TEACHER_COUNT:
            raise RuntimeError("More teacher accounts exist than the demo seed supports.")

        conn.execute(
            """
            INSERT INTO users (fullname, username, password, role, status)
            VALUES ('Borno SUBEB Master Administrator', 'bosubeb@gmail.com', ?, 'SUBEB', 'Active')
            ON CONFLICT(username) DO UPDATE SET
                fullname=excluded.fullname, password=excluded.password,
                role='SUBEB', status='Active'
            """,
            (generate_password_hash(master_password),),
        )

        lgea_logins = set()
        for lgea in lgeas:
            username = f"{name_slug(lgea['lgea_name'])}@bosubeb.com"
            if username in lgea_logins:
                raise RuntimeError(f"Duplicate LGEA demo login generated: {username}")
            lgea_logins.add(username)
            conn.execute(
                """
                INSERT INTO users (fullname, username, password, role, lgea_id, status)
                VALUES (?, ?, ?, 'LGEA', ?, 'Active')
                ON CONFLICT(username) DO UPDATE SET
                    fullname=excluded.fullname, password=excluded.password,
                    role='LGEA', lgea_id=excluded.lgea_id, school_id=NULL,
                    teacher_id=NULL, status='Active'
                """,
                (
                    f"{lgea['lgea_name']} LGEA Administrator",
                    username,
                    generate_password_hash(username.split("@")[0] + teacher_suffix),
                    lgea["id"],
                ),
            )

        session_row = conn.execute(
            "SELECT id FROM academic_sessions ORDER BY is_current DESC, id LIMIT 1"
        ).fetchone()
        if session_row is None:
            raise RuntimeError("No academic session exists in the source database.")
        level_names = [
            row["class_name"]
            for row in conn.execute(
                "SELECT class_name FROM class_levels ORDER BY display_order"
            ).fetchall()
        ]

        teacher_rows = []
        for number, lgea in enumerate(lgeas, 1):
            school_id = find_or_create_school(conn, lgea)
            teacher_id, fullname = create_teacher(
                conn, lgea, school_id, number, f"teacher{number}{teacher_suffix}"
            )
            teacher_rows.append(
                {"id": teacher_id, "school_id": school_id, "fullname": fullname}
            )
            class_rows = create_demo_classes(
                conn, school_id, teacher_id, session_row["id"]
            )
            for pupil_number in range(1, PUPILS_PER_LGEA + 1):
                class_id = class_rows[(pupil_number - 1) % len(class_rows)][0]
                insert_pupil(
                    conn,
                    school_id,
                    class_id,
                    lgea["id"],
                    pupil_number,
                    level_names,
                )

        counts = {
            "teachers": conn.execute(
                "SELECT COUNT(*) FROM teachers WHERE staff_number LIKE 'DEMO-STAFF-%'"
            ).fetchone()[0],
            "pupils": conn.execute(
                "SELECT COUNT(*) FROM pupils WHERE admission_number LIKE 'DEMO-%'"
            ).fetchone()[0],
            "school_records": conn.execute("SELECT COUNT(*) FROM schools").fetchone()[0],
        }
        if counts["teachers"] != TEACHER_COUNT:
            raise RuntimeError(f"Expected 27 demo teachers; found {counts['teachers']}.")
        expected_pupils = len(lgeas) * PUPILS_PER_LGEA
        if counts["pupils"] != expected_pupils:
            raise RuntimeError(
                f"Expected {expected_pupils} demo pupils; found {counts['pupils']}."
            )

        seed_sample_workflows(conn, teacher_rows)
        conn.execute(
            """
            INSERT INTO demo_seed_meta (key, value) VALUES ('dataset', ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
            """,
            (f"synthetic-pupils:{expected_pupils}",),
        )
        conn.execute(
            """
            INSERT INTO demo_seed_meta (key, value)
            VALUES ('source_school_records', ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
            """,
            (str(source_school_records),),
        )
        conn.commit()
        print(
            f"Demo database ready: {DEMO_DB}\n"
            f"Seeded {counts['pupils']:,} synthetic pupils, "
            f"{counts['teachers']} teachers, and 27 LGEA admin accounts."
        )
    except Exception:
        conn.rollback()
        conn.close()
        if created_copy and DEMO_DB.exists():
            DEMO_DB.unlink()
        raise
    else:
        conn.close()


if __name__ == "__main__":
    seed_demo()
