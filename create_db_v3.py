import sqlite3

# =====================================================
# CREATE DATABASE
# =====================================================

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# =====================================================
# LGEAS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lgeas (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lgea_name TEXT UNIQUE NOT NULL,

    chairman TEXT,

    phone TEXT,

    email TEXT,

    status TEXT DEFAULT 'Active'

)
""")

# =====================================================
# SCHOOLS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS schools (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_code TEXT UNIQUE,

    school_name TEXT NOT NULL,

    lgea_name TEXT NOT NULL,

    school_type TEXT DEFAULT 'Public Primary',

    instruction_language TEXT,

    address TEXT,

    status TEXT DEFAULT 'Active',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")
# =====================================================
# USERS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    fullname TEXT NOT NULL,

    username TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL,

    role TEXT NOT NULL,

    lgea_id INTEGER,

    school_id INTEGER,

    status TEXT DEFAULT 'Active',

    last_login TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(lgea_id) REFERENCES lgeas(id),

    FOREIGN KEY(school_id) REFERENCES schools(id)

)
""")

# =====================================================
# ACADEMIC SESSIONS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS academic_sessions (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_name TEXT UNIQUE NOT NULL,

    start_year INTEGER NOT NULL,

    end_year INTEGER NOT NULL,

    status TEXT DEFAULT 'Draft',

    is_current INTEGER DEFAULT 0,

    remarks TEXT,

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(created_by) REFERENCES users(id)

)
""")

# =====================================================
# ACADEMIC TERMS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS academic_terms (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_id INTEGER NOT NULL,

    term_name TEXT NOT NULL,

    opening_date TEXT,

    closing_date TEXT,

    midterm_start TEXT,

    midterm_end TEXT,

    exam_start TEXT,

    exam_end TEXT,

    status TEXT DEFAULT 'Pending',

    is_current INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(session_id) REFERENCES academic_sessions(id)

)
""")

# =====================================================
# DEFAULT SUBEB ADMIN
# =====================================================

cursor.execute("""
INSERT OR IGNORE INTO users
(fullname, username, password, role, status)

VALUES
(
'SUBEB Administrator',
'admin',
'admin123',
'SUBEB',
'Active'
)
""")

conn.commit()

print("AI-KAELP Database V3 (Part 1) Created Successfully.")

conn.close()

# =====================================================
# CLASSES TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS classes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_id INTEGER NOT NULL,

    class_name TEXT NOT NULL,

    class_stream TEXT,

    academic_session TEXT,

    FOREIGN KEY(school_id) REFERENCES schools(id)

)
""")

# =====================================================
# SUBJECTS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    subject_name TEXT NOT NULL,

    subject_code TEXT,

    status TEXT DEFAULT 'Active'

)
""")

# =====================================================
# TEACHERS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS teachers (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_number TEXT UNIQUE,

    fullname TEXT NOT NULL,

    gender TEXT,

    phone TEXT,

    email TEXT,

    qualification TEXT,

    school_id INTEGER,

    class_id INTEGER,

    subject_id INTEGER,

    employment_status TEXT DEFAULT 'Active',

    FOREIGN KEY(school_id) REFERENCES schools(id),

    FOREIGN KEY(class_id) REFERENCES classes(id),

    FOREIGN KEY(subject_id) REFERENCES subjects(id)

)
""")

# =====================================================
# PUPILS TABLE
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS pupils (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    admission_number TEXT UNIQUE,

    fullname TEXT NOT NULL,

    gender TEXT,

    date_of_birth TEXT,

    parent_name TEXT,

    parent_phone TEXT,

    school_id INTEGER,

    class_id INTEGER,

    status TEXT DEFAULT 'Active',

    FOREIGN KEY(school_id) REFERENCES schools(id),

    FOREIGN KEY(class_id) REFERENCES classes(id)

)
""")

# =====================================================
# TEACHER DEPLOYMENT
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS teacher_deployment (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_id INTEGER,

    school_id INTEGER,

    class_id INTEGER,

    subject_id INTEGER,

    academic_session TEXT,

    FOREIGN KEY(teacher_id) REFERENCES teachers(id),

    FOREIGN KEY(school_id) REFERENCES schools(id),

    FOREIGN KEY(class_id) REFERENCES classes(id),

    FOREIGN KEY(subject_id) REFERENCES subjects(id)

)
""")