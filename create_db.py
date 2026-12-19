import sqlite3
from werkzeug.security import generate_password_hash

# ==========================================================
# AI-KAELP DATABASE
# AI-Powered English-Kanuri Assisted Learning Platform
# Borno State Universal Basic Education Board (SUBEB)
# ==========================================================

conn = sqlite3.connect("school.db")
conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()

# ==========================================================
# LGEAS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lgeas(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    lgea_code TEXT UNIQUE NOT NULL,

    lgea_name TEXT UNIQUE NOT NULL,

    senatorial_zone TEXT NOT NULL
        CHECK(
            senatorial_zone IN
            (
                'North',
                'Central',
                'South'
            )
        ),

    chairman TEXT,

    phone TEXT,

    email TEXT,

    address TEXT,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")
# ==========================================================
# SCHOOLS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS schools(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_code TEXT UNIQUE NOT NULL,

    school_name TEXT NOT NULL,

    lgea_id INTEGER NOT NULL,

    school_type TEXT DEFAULT 'Public Primary',

    instruction_language TEXT DEFAULT 'English',

    address TEXT,

    head_teacher_id INTEGER,

    status TEXT DEFAULT 'Active',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(lgea_id)
        REFERENCES lgeas(id)
)
""")

# ==========================================================
# USERS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    fullname TEXT NOT NULL,

    username TEXT UNIQUE NOT NULL,

    password TEXT NOT NULL,

    role TEXT NOT NULL,

    lgea_id INTEGER,

    school_id INTEGER,

    teacher_id INTEGER,

    status TEXT DEFAULT 'Active',

    last_login TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(lgea_id)
        REFERENCES lgeas(id),

    FOREIGN KEY(school_id)
        REFERENCES schools(id)
)
""")

# ==========================================================
# ACTIVITY LOGS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS activity_logs(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER NOT NULL,

    activity TEXT NOT NULL,

    ip_address TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id)
        REFERENCES users(id)
)
""")

# ==========================================================
# NOTIFICATIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS notifications(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    title TEXT NOT NULL,

    message TEXT NOT NULL,

    target_role TEXT,

    target_school INTEGER,

    status TEXT DEFAULT 'Unread',

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(target_school)
        REFERENCES schools(id),

    FOREIGN KEY(created_by)
        REFERENCES users(id)
)
""")

# ==========================================================
# DEFAULT SUBEB ADMIN
# ==========================================================

admin_password = generate_password_hash("admin123")

cursor.execute("""

INSERT OR IGNORE INTO users
(

    fullname,

    username,

    password,

    role,

    status

)

VALUES

(

    'SUBEB Administrator',

    'admin',

    ?,

    'SUBEB',

    'Active'

)

""", (admin_password,))

# ==========================================================
# ACADEMIC SESSIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS academic_sessions(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_name TEXT UNIQUE NOT NULL,

    start_year INTEGER NOT NULL,

    end_year INTEGER NOT NULL,

    status TEXT NOT NULL DEFAULT 'Draft'
        CHECK(status IN ('Draft','Active','Archived')),

    is_current INTEGER DEFAULT 0
        CHECK(is_current IN (0,1)),

    remarks TEXT,

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(created_by)
        REFERENCES users(id)

)
""")

# ==========================================================
# ACADEMIC TERMS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS academic_terms(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    session_id INTEGER NOT NULL,

    term_name TEXT NOT NULL
        CHECK(term_name IN
        (
            'First Term',
            'Second Term',
            'Third Term'
        )),

    opening_date TEXT,

    closing_date TEXT,

    midterm_start TEXT,

    midterm_end TEXT,

    exam_start TEXT,

    exam_end TEXT,

    status TEXT DEFAULT 'Pending'
        CHECK(status IN
        (
            'Pending',
            'Active',
            'Completed'
        )),

    is_current INTEGER DEFAULT 0
        CHECK(is_current IN (0,1)),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(session_id)
        REFERENCES academic_sessions(id)

)
""")

# ==========================================================
# SUBJECTS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS subjects(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    subject_code TEXT UNIQUE,

    subject_name TEXT UNIQUE NOT NULL,

    status TEXT DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

# ==========================================================
# CLASS LEVELS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS class_levels(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    class_name TEXT UNIQUE NOT NULL,

    stage TEXT NOT NULL
        CHECK(stage IN
        (
            'FOUNDATION',
            'INTERMEDIATE',
            'ADVANCED'
        )),

    display_order INTEGER,

    status TEXT DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

# ==========================================================
# STREAMS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS streams(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    stream_name TEXT UNIQUE NOT NULL,

    display_order INTEGER,

    status TEXT DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

# ==========================================================
# CLASSES
# Example:
# P1A, P2B, P6C
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS classes(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_id INTEGER NOT NULL,

    academic_session_id INTEGER NOT NULL,

    class_level_id INTEGER NOT NULL,

    stream_id INTEGER NOT NULL,

    class_teacher_id INTEGER,

    capacity INTEGER DEFAULT 40,

    status TEXT DEFAULT 'Active'
        CHECK(status IN
        (
            'Active',
            'Inactive'
        )),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(academic_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(class_level_id)
        REFERENCES class_levels(id),

    FOREIGN KEY(stream_id)
        REFERENCES streams(id),

    UNIQUE
    (
        school_id,
        academic_session_id,
        class_level_id,
        stream_id
    )

)
""")

# ==========================================================
# DEFAULT SUBJECTS
# ==========================================================

subjects = [

    ("ENG","English"),
    ("MTH","Mathematics"),
    ("BSC","Basic Science"),
    ("BST","Basic Science & Technology"),
    ("SOC","Social Studies"),
    ("CVE","Civic Education"),
    ("AGR","Agricultural Science"),
    ("CCA","Cultural & Creative Arts"),
    ("PHE","Physical & Health Education"),
    ("CRS","Christian Religious Studies"),
    ("IRS","Islamic Religious Studies"),
    ("KAN","Kanuri"),
    ("HAU","Hausa"),
    ("COM","Computer Studies")

]

cursor.executemany("""

INSERT OR IGNORE INTO subjects
(subject_code, subject_name)

VALUES (?,?)

""", subjects)

# ==========================================================
# DEFAULT CLASS LEVELS
# ==========================================================

levels = [

    ("P1","FOUNDATION",1),
    ("P2","FOUNDATION",2),

    ("P3","INTERMEDIATE",3),
    ("P4","INTERMEDIATE",4),

    ("P5","ADVANCED",5),
    ("P6","ADVANCED",6)

]

cursor.executemany("""

INSERT OR IGNORE INTO class_levels
(class_name, stage, display_order)

VALUES (?,?,?)

""", levels)

# ==========================================================
# DEFAULT STREAMS
# ==========================================================

streams = [

    ("A",1),
    ("B",2),
    ("C",3),
    ("D",4),
    ("E",5)

]

cursor.executemany("""

INSERT OR IGNORE INTO streams
(stream_name, display_order)

VALUES (?,?)

""", streams)
# ==========================================================
# TEACHERS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS teachers(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    staff_number TEXT UNIQUE NOT NULL,

    photo TEXT DEFAULT 'default_teacher.png',

    fullname TEXT NOT NULL,

    gender TEXT NOT NULL
        CHECK(gender IN ('Male','Female')),

    date_of_birth TEXT,

    phone TEXT,

    email TEXT,

    address TEXT,

    qualification TEXT,

    employment_type TEXT DEFAULT 'Permanent'
        CHECK(employment_type IN
        (
            'Permanent',
            'Contract',
            'Volunteer',
            'NYSC',
            'Temporary'
        )),

    employment_date TEXT,

    school_id INTEGER NOT NULL,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN
        (
            'Active',
            'Inactive',
            'Transferred',
            'Suspended',
            'Retired'
        )),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id)

)
""")
# ==========================================================
# TEACHER ATTENDANCE
# ==========================================================

cursor.execute("""

CREATE TABLE IF NOT EXISTS teacher_attendance (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_id INTEGER NOT NULL,

    school_id INTEGER NOT NULL,

    attendance_date DATE NOT NULL,

    sign_in_time TIME,

    sign_out_time TIME,

    working_hours REAL DEFAULT 0,

    status TEXT NOT NULL DEFAULT 'Present',

    attendance_method TEXT DEFAULT 'Manual',

    remarks TEXT,

    recorded_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (teacher_id) REFERENCES teachers(id),

    FOREIGN KEY (school_id) REFERENCES schools(id),

    FOREIGN KEY (recorded_by) REFERENCES users(id)

)

""")
cursor.execute("""

CREATE TABLE IF NOT EXISTS teacher_leave (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_id INTEGER NOT NULL,

    school_id INTEGER NOT NULL,

    leave_type TEXT NOT NULL,

    start_date DATE NOT NULL,

    end_date DATE NOT NULL,

    reason TEXT,

    attachment TEXT,

    status TEXT DEFAULT 'Pending',

    approved_by INTEGER,

    approval_date DATE,

    remarks TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (teacher_id) REFERENCES teachers(id),

    FOREIGN KEY (school_id) REFERENCES schools(id),

    FOREIGN KEY (approved_by) REFERENCES users(id)

)

""")
# ==========================================================
# TEACHER DEPLOYMENTS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS teacher_deployments(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    teacher_id INTEGER NOT NULL,

    academic_session_id INTEGER NOT NULL,

    school_id INTEGER NOT NULL,

    class_id INTEGER,

    subject_id INTEGER,

    is_class_teacher INTEGER DEFAULT 0
        CHECK(is_class_teacher IN (0,1)),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id),

    FOREIGN KEY(academic_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(class_id)
        REFERENCES classes(id),

    FOREIGN KEY(subject_id)
        REFERENCES subjects(id)

)
""")

# ==========================================================
# GUARDIANS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS guardians(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    fullname TEXT NOT NULL,

    relationship TEXT,

    phone TEXT,

    alternative_phone TEXT,

    address TEXT,

    occupation TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

# ==========================================================
# PUPILS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS pupils(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    admission_number TEXT UNIQUE NOT NULL,

    fullname TEXT NOT NULL,

    gender TEXT NOT NULL
        CHECK(gender IN ('Male','Female')),

    date_of_birth TEXT,

    admission_date TEXT,

    school_id INTEGER NOT NULL,

    current_class_id INTEGER NOT NULL,

    guardian_id INTEGER,

    photo TEXT,

    status TEXT NOT NULL DEFAULT 'Active'
        CHECK(status IN
        (
            'Active',
            'Transferred',
            'Graduated',
            'Dropped',
            'Inactive'
        )),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(current_class_id)
        REFERENCES classes(id),

    FOREIGN KEY(guardian_id)
        REFERENCES guardians(id)

)
""")

# ==========================================================
# PUPIL PROMOTIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS pupil_promotions(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    academic_session_id INTEGER NOT NULL,

    from_class_id INTEGER,

    to_class_id INTEGER,

    promotion_status TEXT
        CHECK(promotion_status IN
        (
            'Promoted',
            'Repeated'
        )),

    remarks TEXT,

    promoted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(academic_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(from_class_id)
        REFERENCES classes(id),

    FOREIGN KEY(to_class_id)
        REFERENCES classes(id)

)
""")

# ==========================================================
# PUPIL TRANSFERS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS pupil_transfers(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    from_school_id INTEGER,

    to_school_id INTEGER,

    transfer_date TEXT,

    reason TEXT,

    approved_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(from_school_id)
        REFERENCES schools(id),

    FOREIGN KEY(to_school_id)
        REFERENCES schools(id),

    FOREIGN KEY(approved_by)
        REFERENCES users(id)

)
""")

# ==========================================================
# SCHEME OF WORK
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS scheme_of_work(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    subject_id INTEGER NOT NULL,

    class_level_id INTEGER NOT NULL,

    academic_term_id INTEGER NOT NULL,

    week_number INTEGER NOT NULL,

    topic_title TEXT NOT NULL,

    learning_objectives TEXT,

    teacher_activities TEXT,

    pupil_activities TEXT,

    teaching_aids TEXT,

    reference_materials TEXT,

    status TEXT DEFAULT 'Active'
        CHECK(status IN ('Active','Inactive')),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(subject_id)
        REFERENCES subjects(id),

    FOREIGN KEY(class_level_id)
        REFERENCES class_levels(id),

    FOREIGN KEY(academic_term_id)
        REFERENCES academic_terms(id)

)
""")

# ==========================================================
# OFFICIAL LESSONS
# ==========================================================

cursor.execute("DROP TABLE IF EXISTS official_lessons")

cursor.execute("""
CREATE TABLE official_lessons(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    scheme_id INTEGER NOT NULL,

    lesson_code TEXT UNIQUE,

    english_title TEXT NOT NULL,

    kanuri_title TEXT NOT NULL,

    lesson_pattern TEXT NOT NULL
        CHECK(lesson_pattern IN
        (
            'FOUNDATION',
            'INTERMEDIATE',
            'ADVANCED'
        )),

    english_objectives TEXT,

    kanuri_objectives TEXT,

    teacher_notes TEXT,

    assessment_notes TEXT,

    homework TEXT,

    duration_minutes INTEGER DEFAULT 35,

    version INTEGER DEFAULT 1,

    status TEXT DEFAULT 'Draft'
        CHECK(status IN
        (
            'Draft',
            'Submitted',
            'Approved',
            'Published',
            'Archived'
        )),

    created_by INTEGER,

    approved_by INTEGER,

    published_at TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(scheme_id) REFERENCES scheme_of_work(id),

    FOREIGN KEY(created_by) REFERENCES users(id),

    FOREIGN KEY(approved_by) REFERENCES users(id)

)
""")
# ==========================================================
# SCHOOL LESSONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS school_lessons(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    school_id INTEGER NOT NULL,

    teacher_id INTEGER NOT NULL,

    scheme_id INTEGER,

    lesson_title TEXT NOT NULL,

    lesson_pattern TEXT NOT NULL,

    status TEXT DEFAULT 'Draft'
        CHECK(status IN
        (
            'Draft',
            'Submitted',
            'Approved',
            'Published',
            'Rejected'
        )),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(school_id)
        REFERENCES schools(id),

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id),

    FOREIGN KEY(scheme_id)
        REFERENCES scheme_of_work(id)

)
""")

# ==========================================================
# LESSON SECTIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_sections(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    official_lesson_id INTEGER,

    school_lesson_id INTEGER,

    section_order INTEGER NOT NULL,

    section_type TEXT NOT NULL
        CHECK(section_type IN
        (
            'COVER',
            'OBJECTIVES',
            'ALPHABET',
            'LETTER',
            'NUMBER',
            'COLOUR',
            'SHAPE',
            'GREETING',
            'VOCABULARY',
            'SENTENCE',
            'CONVERSATION',
            'MINI_STORY',
            'READING',
            'TRANSLATION',
            'GRAMMAR',
            'ACTIVITY',
            'EXERCISE',
            'QUIZ',
            'HOMEWORK',
            'SUMMARY'
        )),

    section_title TEXT NOT NULL,

    section_description TEXT,

    instructions TEXT,

    teacher_notes TEXT,

    learning_objective TEXT,

    estimated_minutes INTEGER DEFAULT 5,

    display_order INTEGER DEFAULT 1,

    background_color TEXT DEFAULT '#FFFFFF',

    icon TEXT,

    image_path TEXT,

    audio_path TEXT,

    allow_skip INTEGER DEFAULT 0
        CHECK(allow_skip IN (0,1)),

    is_required INTEGER DEFAULT 1
        CHECK(is_required IN (0,1)),

    is_visible INTEGER DEFAULT 1
        CHECK(is_visible IN (0,1)),

    status TEXT DEFAULT 'Draft'
        CHECK(status IN
        (
            'Draft',
            'Published',
            'Archived'
        )),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(official_lesson_id)
        REFERENCES official_lessons(id)
        ON DELETE CASCADE,

    FOREIGN KEY(school_lesson_id)
        REFERENCES school_lessons(id)
        ON DELETE CASCADE

)
""")
# ==========================================================
# PRESENTATION THEMES
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS presentation_themes(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    theme_name TEXT UNIQUE NOT NULL,

    education_stage TEXT NOT NULL
        CHECK(education_stage IN
        (
            'FOUNDATION',
            'INTERMEDIATE',
            'ADVANCED'
        )),

    background_color TEXT,

    card_color TEXT,

    button_color TEXT,

    text_color TEXT,

    font_family TEXT,

    animation TEXT,

    icon_set TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

)
""")

# ==========================================================
# DEFAULT PRESENTATION THEMES
# ==========================================================

themes = [

(
"Foundation Theme",
"FOUNDATION",
"#E3F2FD",
"#FFFFFF",
"#2196F3",
"#000000",
"Poppins",
"fade",
"kids"
),

(
"Intermediate Theme",
"INTERMEDIATE",
"#FFF8E1",
"#FFFFFF",
"#FF9800",
"#000000",
"Poppins",
"slide",
"school"
),

(
"Advanced Theme",
"ADVANCED",
"#ECEFF1",
"#FFFFFF",
"#4CAF50",
"#000000",
"Poppins",
"zoom",
"academic"
)

]

cursor.executemany("""

INSERT OR IGNORE INTO presentation_themes
(
theme_name,
education_stage,
background_color,
card_color,
button_color,
text_color,
font_family,
animation,
icon_set
)

VALUES (?,?,?,?,?,?,?,?,?)

""", themes)

# ==========================================================
# LESSON ITEMS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS lesson_items(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    section_id INTEGER NOT NULL,

    item_order INTEGER NOT NULL,

    -- =====================================================
    -- COMPONENT TYPE
    -- =====================================================

    item_type TEXT NOT NULL
        CHECK(item_type IN
        (
            'OBJECTIVES',
            'LETTER',
            'ALPHABET',
            'NUMBER',
            'COLOUR',
            'SHAPE',
            'GREETING',
            'VOCABULARY',
            'WORD',
            'SENTENCE',
            'CONVERSATION',
            'MINI_STORY',
            'READING',
            'TRANSLATION',
            'GRAMMAR',
            'ACTIVITY',
            'EXERCISE',
            'QUIZ',
            'HOMEWORK',
            'SUMMARY',
            'PARAGRAPH',
            'PICTURE',
            'AUDIO',
            'VIDEO'
        )),

    -- =====================================================
    -- ACTIVITY STUDIO
    -- =====================================================

    activity_type TEXT
        CHECK(activity_type IN
        (
            'Repeat After Me',
            'Look and Say',
            'Point and Identify',
            'Count Together',
            'Sing Together',
            'Match Picture',
            'Question and Answer',
            'Role Play',
            'Classroom Action',
            'Game',
            'Practice',
            'Revision'
        ) OR activity_type IS NULL),

    -- =====================================================
    -- NUMBER STUDIO
    -- =====================================================

    number_value INTEGER,

    -- =====================================================
    -- TEXT CONTENT
    -- =====================================================

    english_text TEXT,

    kanuri_text TEXT,

    pronunciation TEXT,

    -- =====================================================
    -- MEDIA
    -- =====================================================

    media_id INTEGER,

    -- =====================================================
    -- TEACHER NOTES
    -- =====================================================

    notes TEXT,

    -- =====================================================
    -- PRESENTATION
    -- =====================================================

    display_seconds INTEGER DEFAULT 0,

    is_active INTEGER DEFAULT 1
        CHECK(is_active IN (0,1)),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- =====================================================
    -- RELATIONSHIPS
    -- =====================================================

    FOREIGN KEY(section_id)
        REFERENCES lesson_sections(id)
        ON DELETE CASCADE,

    FOREIGN KEY(media_id)
        REFERENCES media_library(id)
        ON DELETE SET NULL

)
""")
# ==========================================================
# ASSESSMENTS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS assessments(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    official_lesson_id INTEGER,

    school_lesson_id INTEGER,

    title TEXT NOT NULL,

    assessment_type TEXT NOT NULL
        CHECK(assessment_type IN
        (
            'Lesson Quiz',
            'Practice Quiz',
            'Homework',
            'Weekly Test',
            'Mid-Term Test',
            'Examination'
        )),

    total_marks INTEGER DEFAULT 0,

    duration_minutes INTEGER,

    instructions TEXT,

    pass_mark REAL DEFAULT 40,

    status TEXT DEFAULT 'Draft'
        CHECK(status IN
        (
            'Draft',
            'Published',
            'Closed'
        )),

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(official_lesson_id)
        REFERENCES official_lessons(id),

    FOREIGN KEY(school_lesson_id)
        REFERENCES school_lessons(id),

    FOREIGN KEY(created_by)
        REFERENCES users(id)

)
""")

# ==========================================================
# ASSESSMENT QUESTIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS assessment_questions(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    assessment_id INTEGER NOT NULL,

    question_number INTEGER NOT NULL,

    question_type TEXT NOT NULL
        CHECK(question_type IN
        (
            'MCQ',
            'TRUE_FALSE',
            'SHORT_ANSWER',
            'PICTURE_MATCHING'
        )),

    question TEXT NOT NULL,

    media_id INTEGER,

    marks REAL DEFAULT 1,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(assessment_id)
        REFERENCES assessments(id),

    FOREIGN KEY(media_id)
        REFERENCES media_library(id)

)
""")

# ==========================================================
# ASSESSMENT OPTIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS assessment_options(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    question_id INTEGER NOT NULL,

    option_label TEXT,

    option_text TEXT,

    media_id INTEGER,

    is_correct INTEGER DEFAULT 0
        CHECK(is_correct IN (0,1)),

    FOREIGN KEY(question_id)
        REFERENCES assessment_questions(id),

    FOREIGN KEY(media_id)
        REFERENCES media_library(id)

)
""")

# ==========================================================
# PUPIL ASSESSMENT RESULTS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS assessment_results(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    assessment_id INTEGER NOT NULL,

    pupil_id INTEGER NOT NULL,

    score REAL DEFAULT 0,

    total_marks REAL DEFAULT 0,

    percentage REAL DEFAULT 0,

    grade TEXT,

    remarks TEXT,

    started_at TEXT,

    submitted_at TEXT,

    FOREIGN KEY(assessment_id)
        REFERENCES assessments(id),

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    UNIQUE
    (
        assessment_id,
        pupil_id
    )

)
""")
# ==========================================================
# QUIZZES
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS quizzes(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    official_lesson_id INTEGER NOT NULL,

    title TEXT NOT NULL,

    instructions TEXT,

    quiz_type TEXT DEFAULT 'Official'
        CHECK(quiz_type IN
        (
            'Official',
            'Classroom'
        )),

    pass_mark INTEGER DEFAULT 50,

    time_limit_minutes INTEGER DEFAULT 20,

    total_questions INTEGER DEFAULT 0,

    status TEXT DEFAULT 'Draft'
        CHECK(status IN
        (
            'Draft',
            'Published',
            'Closed'
        )),

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(official_lesson_id)
        REFERENCES official_lessons(id)
        ON DELETE CASCADE,

    FOREIGN KEY(created_by)
        REFERENCES users(id)

)
""")
# ==========================================================
# QUIZ QUESTIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_questions(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    quiz_id INTEGER NOT NULL,

    question_order INTEGER NOT NULL,

    question_type TEXT NOT NULL
        CHECK(question_type IN
        (
            'Multiple Choice',
            'True or False',
            'Fill in Blank',
            'Picture',
            'Audio',
            'Translation',
            'Oral'
        )),

    question TEXT NOT NULL,

    answer_text TEXT,

    image_media_id INTEGER,

    audio_media_id INTEGER,

    marks INTEGER DEFAULT 1,

    difficulty TEXT DEFAULT 'Easy'
        CHECK(difficulty IN
        (
            'Easy',
            'Medium',
            'Hard'
        )),

    explanation TEXT,

    is_active INTEGER DEFAULT 1
        CHECK(is_active IN (0,1)),

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(quiz_id)
        REFERENCES quizzes(id)
        ON DELETE CASCADE,

    FOREIGN KEY(image_media_id)
        REFERENCES media_library(id)
        ON DELETE SET NULL,

    FOREIGN KEY(audio_media_id)
        REFERENCES media_library(id)
        ON DELETE SET NULL

)
""")
# ==========================================================
# QUIZ OPTIONS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_options(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    question_id INTEGER NOT NULL,

    option_a TEXT,

    option_b TEXT,

    option_c TEXT,

    option_d TEXT,

    correct_option TEXT
        CHECK(correct_option IN
        (
            'A',
            'B',
            'C',
            'D'
        )),

    explanation TEXT,

    FOREIGN KEY(question_id)
        REFERENCES quiz_questions(id)
        ON DELETE CASCADE

)
""")
# ==========================================================
# QUIZ ATTEMPTS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_attempts(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    quiz_id INTEGER NOT NULL,

    pupil_id INTEGER NOT NULL,

    teacher_id INTEGER,

    school_id INTEGER,

    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    submitted_at TIMESTAMP,

    score REAL DEFAULT 0,

    percentage REAL DEFAULT 0,

    grade TEXT,

    remarks TEXT,

    status TEXT DEFAULT 'In Progress'
        CHECK(status IN
        (
            'In Progress',
            'Completed'
        )),

    FOREIGN KEY(quiz_id)
        REFERENCES quizzes(id)
        ON DELETE CASCADE,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id)
        ON DELETE CASCADE,

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id),

    FOREIGN KEY(school_id)
        REFERENCES schools(id)

)
""")
# ==========================================================
# QUIZ ANSWERS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_answers(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    attempt_id INTEGER NOT NULL,

    question_id INTEGER NOT NULL,

    selected_option TEXT,

    is_correct INTEGER DEFAULT 0,

    marks_awarded REAL DEFAULT 0,

    FOREIGN KEY(attempt_id)
        REFERENCES quiz_attempts(id)
        ON DELETE CASCADE,

    FOREIGN KEY(question_id)
        REFERENCES quiz_questions(id)
        ON DELETE CASCADE

)
""")
# ==========================================================
# QUESTION RESPONSES
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_responses(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    attempt_id INTEGER NOT NULL,

    question_id INTEGER NOT NULL,

    selected_option TEXT,

    is_correct INTEGER DEFAULT 0,

    marks_awarded REAL DEFAULT 0,

    FOREIGN KEY(attempt_id)
        REFERENCES quiz_attempts(id)
        ON DELETE CASCADE,

    FOREIGN KEY(question_id)
        REFERENCES quiz_questions(id)
        ON DELETE CASCADE

)
""")
# ==========================================================
# DAILY ATTENDANCE
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    attendance_date TEXT NOT NULL,

    academic_session_id INTEGER NOT NULL,

    term_id INTEGER NOT NULL,

    class_id INTEGER NOT NULL,

    pupil_id INTEGER NOT NULL,

    attendance_status TEXT NOT NULL
        CHECK(attendance_status IN
        (
            'Present',
            'Absent',
            'Late',
            'Excused'
        )),

    remarks TEXT,

    recorded_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(academic_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(term_id)
        REFERENCES academic_terms(id),

    FOREIGN KEY(class_id)
        REFERENCES classes(id),

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(recorded_by)
        REFERENCES users(id),

    UNIQUE
    (
        attendance_date,
        class_id,
        pupil_id
    )

)
""")

# ==========================================================
# TERM RESULTS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS term_results(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    academic_session_id INTEGER NOT NULL,

    term_id INTEGER NOT NULL,

    subject_id INTEGER NOT NULL,

    continuous_assessment REAL DEFAULT 0,

    examination REAL DEFAULT 0,

    total_score REAL DEFAULT 0,

    grade TEXT,

    remark TEXT,

    teacher_id INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(academic_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(term_id)
        REFERENCES academic_terms(id),

    FOREIGN KEY(subject_id)
        REFERENCES subjects(id),

    FOREIGN KEY(teacher_id)
        REFERENCES teachers(id),

    UNIQUE
    (
        pupil_id,
        academic_session_id,
        term_id,
        subject_id
    )

)
""")

# ==========================================================
# REPORT CARDS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS report_cards(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    pupil_id INTEGER NOT NULL,

    academic_session_id INTEGER NOT NULL,

    term_id INTEGER NOT NULL,

    class_id INTEGER NOT NULL,

    overall_average REAL,

    overall_grade TEXT,

    class_position INTEGER,

    attendance_percentage REAL,

    teacher_remark TEXT,

    headteacher_remark TEXT,

    generated_by INTEGER,

    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(pupil_id)
        REFERENCES pupils(id),

    FOREIGN KEY(academic_session_id)
        REFERENCES academic_sessions(id),

    FOREIGN KEY(term_id)
        REFERENCES academic_terms(id),

    FOREIGN KEY(class_id)
        REFERENCES classes(id),

    FOREIGN KEY(generated_by)
        REFERENCES users(id)

)
""")

# ==========================================================
# MEDIA LIBRARY
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS media_library(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    media_code TEXT UNIQUE,

    title TEXT NOT NULL,

    media_type TEXT NOT NULL
        CHECK(media_type IN
        (
            'Image',
            'Audio',
            'Video',
            'Document'
        )),

    language TEXT,

    file_path TEXT NOT NULL,

    thumbnail_path TEXT,

    duration_seconds INTEGER,

    uploaded_by INTEGER,

    status TEXT DEFAULT 'Active',

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(uploaded_by)
        REFERENCES users(id)

)
""")

# ==========================================================
# TRANSLATION DICTIONARY
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS translation_dictionary(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    english_text TEXT NOT NULL,

    kanuri_text TEXT NOT NULL,

    pronunciation TEXT,

    word_category TEXT,

    media_id INTEGER,

    created_by INTEGER,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(media_id)
        REFERENCES media_library(id),

    FOREIGN KEY(created_by)
        REFERENCES users(id)

)
""")

# ==========================================================
# SYSTEM SETTINGS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS system_settings(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    setting_key TEXT UNIQUE,

    setting_value TEXT,

    description TEXT

)
""")

# ==========================================================
# ACTIVITY LOGS
# ==========================================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS activity_logs(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    user_id INTEGER,

    activity TEXT,

    ip_address TEXT,

    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY(user_id)
        REFERENCES users(id)

)
""")

# ==========================================================
# DATABASE INDEXES
# ==========================================================

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_pupil_school
ON pupils(school_id)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_pupil_class
ON pupils(current_class_id)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_teacher_school
ON teachers(school_id)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_scheme
ON scheme_of_work(subject_id,class_level_id)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_attendance
ON attendance(attendance_date)
""")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_results
ON term_results(pupil_id)
""")
# ==========================================================
# DEFAULT STREAMS
# ==========================================================

streams = [

    ("A",1),
    ("B",2),
    ("C",3),
    ("D",4),
    ("E",5)

]

cursor.executemany("""

INSERT OR IGNORE INTO streams
(stream_name, display_order)

VALUES (?,?)

""", streams)

# ==========================================================
# DEFAULT SUBEB ADMINISTRATOR
# ==========================================================

cursor.execute("""

SELECT id

FROM users

WHERE username='admin'

""")

if cursor.fetchone() is None:

    cursor.execute("""

    INSERT INTO users(

        fullname,

        username,

        password,

        role,

        status

    )

    VALUES(

        ?,?,?,?,?

    )

    """,(

 "SUBEB Administrator",

"SUBEB001",

generate_password_hash("123456"),

"SUBEB",

"Active"

    ))
# ==========================================================
# SAVE DATABASE
# ==========================================================

conn.commit()

conn.close()

print("=" * 70)
print(" AI-KAELP Production Database Created Successfully ")
print("=" * 70)

