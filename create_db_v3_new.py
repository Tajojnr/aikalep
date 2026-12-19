import sqlite3

# =====================================================
# AI-KAELP DATABASE V3
# Borno State Universal Basic Education Board (SUBEB)
# =====================================================

conn = sqlite3.connect("school.db")
cursor = conn.cursor()

# Enable Foreign Keys
cursor.execute("PRAGMA foreign_keys = ON")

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

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)

""")

# =====================================================
# SCHOOLS TABLE
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS schools (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_code TEXT UNIQUE NOT NULL,

    school_name TEXT NOT NULL,

    lgea_name TEXT NOT NULL,

    school_type TEXT NOT NULL DEFAULT 'Public Primary',

    instruction_language TEXT DEFAULT 'Kanuri',

    address TEXT,

    head_teacher_id INTEGER,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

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

    role TEXT NOT NULL
        CHECK(role IN
        (
            'SUBEB',
            'LGEA',
            'HEADTEACHER',
            'TEACHER'
        )),

    lgea_id INTEGER,

    school_id INTEGER,

    teacher_id INTEGER,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    last_login TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(lgea_id)
        REFERENCES lgeas(id),

    FOREIGN KEY(school_id)
        REFERENCES schools(id)

)

""")

# =====================================================
# DEFAULT SUBEB ADMIN
# =====================================================

cursor.execute("""

INSERT OR IGNORE INTO users
(
    id,
    fullname,
    username,
    password,
    role,
    status
)

VALUES
(
    1,
    'SUBEB Administrator',
    'admin',
    'admin123',
    'SUBEB',
    'Active'
)

""")

# =====================================================
# ACADEMIC SESSIONS
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS academic_sessions (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_name TEXT UNIQUE NOT NULL,

    start_year INTEGER NOT NULL,

    end_year INTEGER NOT NULL,

    status TEXT NOT NULL DEFAULT 'Draft'
        CHECK(status IN
        (
            'Draft',
            'Active',
            'Closed',
            'Archived'
        )),

    is_current INTEGER DEFAULT 0,

    remarks TEXT,

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(created_by)
        REFERENCES users(id)

)

""")

# =====================================================
# ACADEMIC TERMS
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS academic_terms (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_id INTEGER NOT NULL,

    term_name TEXT NOT NULL
        CHECK(term_name IN
        (
            'Term 1',
            'Term 2',
            'Term 3'
        )),

    opening_date TEXT,

    closing_date TEXT,

    midterm_start TEXT,

    midterm_end TEXT,

    exam_start TEXT,

    exam_end TEXT,

    status TEXT NOT NULL DEFAULT 'Pending'
        CHECK(status IN
        (
            'Pending',
            'Current',
            'Completed'
        )),

    is_current INTEGER DEFAULT 0,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id),

    UNIQUE(session_id, term_name)

)

""")
# =====================================================
# OFFICIAL LESSONS
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS official_lessons (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_code TEXT UNIQUE,

    title TEXT NOT NULL,

    subject_id INTEGER NOT NULL,

    class_level TEXT NOT NULL,

    week INTEGER NOT NULL,

    term_id INTEGER NOT NULL,

    session_id INTEGER NOT NULL,

    lesson_type TEXT DEFAULT 'Official',

    learning_engine TEXT,

    learning_objectives TEXT,

    teacher_notes TEXT,

    moral_lesson TEXT,

    estimated_minutes INTEGER DEFAULT 35,

    status TEXT DEFAULT 'Draft',

    published_by INTEGER,

    published_at TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(subject_id) REFERENCES subjects(id),

    FOREIGN KEY(term_id) REFERENCES academic_terms(id),

    FOREIGN KEY(session_id) REFERENCES academic_sessions(id),

    FOREIGN KEY(published_by) REFERENCES users(id)

)
""")
# =====================================================
# LESSON SLIDES
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_slides (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    slide_number INTEGER NOT NULL,

    slide_title TEXT,

    slide_type TEXT NOT NULL,

    display_order INTEGER,

    status TEXT DEFAULT 'Active',

    FOREIGN KEY(lesson_id)
    REFERENCES official_lessons(id)

)
""")

# =====================================================
# LESSON IMAGES
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_images (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    slide_id INTEGER,

    image_title TEXT,

    image_path TEXT,

    caption_english TEXT,

    caption_kanuri TEXT,

    FOREIGN KEY(slide_id)
    REFERENCES lesson_slides(id)

)
""")
# =====================================================
# LESSON AUDIO
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_audio (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    slide_id INTEGER,

    audio_title TEXT,

    audio_path TEXT,

    language TEXT,

    FOREIGN KEY(slide_id)
    REFERENCES lesson_slides(id)

)
""")

# =====================================================
# LESSON VOCABULARY
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_vocabulary (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    english_word TEXT NOT NULL,

    kanuri_word TEXT NOT NULL,

    pronunciation TEXT,

    image_id INTEGER,

    audio_id INTEGER,

    display_order INTEGER,

    FOREIGN KEY(lesson_id)
    REFERENCES official_lessons(id)

)
""")
# =====================================================
# LESSON SENTENCES
# =====================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_sentences (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lesson_id INTEGER NOT NULL,

    english_sentence TEXT,

    kanuri_translation TEXT,

    audio_id INTEGER,

    display_order INTEGER,

    FOREIGN KEY(lesson_id)
    REFERENCES official_lessons(id)

)
""")
# =====================================================
# CLASSES TABLE
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS classes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_id INTEGER NOT NULL,

    session_id INTEGER NOT NULL,

    class_level TEXT NOT NULL
        CHECK(class_level IN
        (
            'P1',
            'P2',
            'P3',
            'P4',
            'P5',
            'P6'
        )),

    stream TEXT NOT NULL,

    class_name TEXT NOT NULL,

    class_teacher_id INTEGER,

    capacity INTEGER DEFAULT 40,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id),

    UNIQUE(school_id, session_id, class_name)

)

""")

# =====================================================
# SUBJECTS TABLE
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS subjects (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    subject_code TEXT UNIQUE,

    subject_name TEXT NOT NULL,

    description TEXT,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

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

    gender TEXT
        CHECK(gender IN ('Male','Female')),

    phone TEXT,

    email TEXT,

    qualification TEXT,

    school_id INTEGER NOT NULL,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN
        (
            'Active',
            'Transferred',
            'Retired',
            'Inactive'
        )),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id)

)

""")

# =====================================================
# TEACHER DEPLOYMENT TABLE
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS teacher_deployment (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_id INTEGER NOT NULL,

    school_id INTEGER NOT NULL,

    class_id INTEGER NOT NULL,

    subject_id INTEGER,

    session_id INTEGER NOT NULL,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    assigned_date TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id),

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(class_id)
        REFERENCES classes(id),

    FOREIGN KEY(subject_id)
        REFERENCES subjects(id),

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id)

)

""")

# =====================================================
# PUPILS TABLE
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS pupils (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    admission_number TEXT UNIQUE NOT NULL,

    emis_number TEXT UNIQUE,

    fullname TEXT NOT NULL,

    gender TEXT
        CHECK(gender IN ('Male','Female')),

    date_of_birth TEXT,

    parent_name TEXT,

    parent_phone TEXT,

    address TEXT,

    school_id INTEGER NOT NULL,

    class_id INTEGER NOT NULL,

    session_id INTEGER NOT NULL,

    admission_date TEXT,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN
        (
            'Active',
            'Transferred',
            'Graduated',
            'Dropped',
            'Inactive'
        )),

    registered_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(class_id)
        REFERENCES classes(id),

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(registered_by)
        REFERENCES users(id)

)

""")

# =====================================================
# PUPIL PROMOTION HISTORY
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS pupil_promotions (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    from_class_id INTEGER,

    to_class_id INTEGER,

    from_session_id INTEGER,

    to_session_id INTEGER,

    promoted_by INTEGER,

    promotion_date TEXT,

    remarks TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(from_class_id)
        REFERENCES classes(id),

    FOREIGN KEY(to_class_id)
        REFERENCES classes(id),

    FOREIGN KEY(from_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(to_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(promoted_by)
        REFERENCES users(id)

)

""")

# =====================================================
# ATTENDANCE TABLE
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS attendance (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    school_id INTEGER NOT NULL,

    class_id INTEGER NOT NULL,

    teacher_id INTEGER NOT NULL,

    session_id INTEGER NOT NULL,

    term_id INTEGER NOT NULL,

    attendance_date TEXT NOT NULL,

    status TEXT NOT NULL
        CHECK(status IN
        (
            'Present',
            'Absent',
            'Late',
            'Excused'
        )),

    remarks TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(class_id)
        REFERENCES classes(id),

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id),

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(term_id)
        REFERENCES academic_terms(id),

    UNIQUE
    (
        pupil_id,
        attendance_date
    )

)

""")

# =====================================================
# ATTENDANCE SUMMARY
# =====================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS attendance_summary (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    session_id INTEGER NOT NULL,

    term_id INTEGER NOT NULL,

    total_present INTEGER DEFAULT 0,

    total_absent INTEGER DEFAULT 0,

    total_late INTEGER DEFAULT 0,

    total_excused INTEGER DEFAULT 0,

    attendance_percentage REAL DEFAULT 0,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(term_id)
        REFERENCES academic_terms(id),

    UNIQUE
    (
        pupil_id,
        session_id,
        term_id
    )

)

""")

   