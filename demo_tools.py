import os
import hmac
import secrets
import sqlite3
from datetime import date, datetime
from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, session


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(
    os.getenv("AI_KAELP_DB", os.path.join(BASE_DIR, "school.db"))
)
demo_tools = Blueprint("demo_tools", __name__)

LEAVE_TYPES = ("Sick", "Maternity", "Annual", "Emergency", "Other")
ISSUE_CATEGORIES = (
    "Facilities",
    "Learning materials",
    "Staffing",
    "Safety",
    "Water and sanitation",
    "Other",
)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def issue_csrf_token():
    token = session.get("demo_csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["demo_csrf_token"] = token
    return token


@demo_tools.context_processor
def inject_demo_csrf_token():
    return {"csrf_token": issue_csrf_token()}


def require_csrf_token():
    expected = session.get("demo_csrf_token")
    provided = request.form.get("csrf_token", "")
    if not expected or not provided or not hmac.compare_digest(expected, provided):
        abort(400)


def require_roles(*roles):
    def decorate(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if not session.get("user_id"):
                return redirect("/")
            if session.get("role") not in roles:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorate


def ensure_issue_table(conn):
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


def leave_scope_sql(role):
    if role == "LGEA":
        return "s.lgea_id=?", (session.get("lgea_id"),)
    if role == "HEADTEACHER":
        return "tl.school_id=?", (session.get("school_id"),)
    return "1=1", ()


def issue_scope_sql(role):
    if role == "LGEA":
        return "s.lgea_id=?", (session.get("lgea_id"),)
    if role in ("HEADTEACHER", "TEACHER"):
        return "r.school_id=?", (session.get("school_id"),)
    return "1=1", ()


@demo_tools.route("/my_profile")
@require_roles("TEACHER")
def my_profile():
    teacher_id = session.get("teacher_id")
    if not teacher_id:
        abort(403)

    conn = get_connection()
    teacher = conn.execute(
        """
        SELECT t.*, s.school_name, l.lgea_name
        FROM teachers t
        JOIN schools s ON s.id=t.school_id
        JOIN lgeas l ON l.id=s.lgea_id
        WHERE t.id=?
        """,
        (teacher_id,),
    ).fetchone()
    conn.close()
    if teacher is None:
        abort(404)
    return render_template("my_profile.html", teacher=teacher)


@demo_tools.route("/my_attendance", methods=["GET", "POST"])
@require_roles("TEACHER")
def my_attendance():
    teacher_id = session.get("teacher_id")
    if not teacher_id:
        abort(403)
    if request.method == "POST":
        require_csrf_token()

    conn = get_connection()
    teacher = conn.execute(
        "SELECT id, school_id FROM teachers WHERE id=?",
        (teacher_id,),
    ).fetchone()
    if teacher is None:
        conn.close()
        abort(404)

    today = date.today().isoformat()
    if request.method == "POST":
        action = request.form.get("action")
        now = datetime.now()
        record = conn.execute(
            """
            SELECT id, sign_in_time, sign_out_time
            FROM teacher_attendance
            WHERE teacher_id=? AND attendance_date=?
            ORDER BY id DESC LIMIT 1
            """,
            (teacher_id, today),
        ).fetchone()

        if action == "in":
            if record:
                flash("A simulated attendance record already exists for today.", "info")
            else:
                conn.execute(
                    """
                    INSERT INTO teacher_attendance
                    (teacher_id, school_id, attendance_date, sign_in_time, status,
                     attendance_method, remarks, recorded_by)
                    VALUES (?, ?, ?, ?, 'Present', 'RFID (simulated)',
                            'Demo check-in; no physical reader connected.', ?)
                    """,
                    (
                        teacher_id,
                        teacher["school_id"],
                        today,
                        now.strftime("%H:%M:%S"),
                        session["user_id"],
                    ),
                )
                conn.commit()
                flash("Simulated RFID check-in recorded.", "success")
        elif action == "out":
            if not record or not record["sign_in_time"] or record["sign_out_time"]:
                flash("There is no open attendance record to check out.", "warning")
            else:
                try:
                    start_time = datetime.strptime(
                        record["sign_in_time"], "%H:%M:%S"
                    ).time()
                except ValueError:
                    start_time = datetime.strptime(
                        record["sign_in_time"], "%H:%M"
                    ).time()
                start = now.replace(
                    hour=start_time.hour,
                    minute=start_time.minute,
                    second=start_time.second,
                    microsecond=0,
                )
                hours = max(0, round((now - start).total_seconds() / 3600, 2))
                conn.execute(
                    """
                    UPDATE teacher_attendance
                    SET sign_out_time=?, working_hours=?
                    WHERE id=?
                    """,
                    (now.strftime("%H:%M:%S"), max(0, hours), record["id"]),
                )
                conn.commit()
                flash("Simulated RFID check-out recorded.", "success")
        else:
            conn.close()
            abort(400)
        conn.close()
        return redirect("/my_attendance")

    attendance = conn.execute(
        """
        SELECT attendance_date, sign_in_time, sign_out_time, working_hours,
               status, attendance_method
        FROM teacher_attendance
        WHERE teacher_id=?
        ORDER BY attendance_date DESC, id DESC
        LIMIT 20
        """,
        (teacher_id,),
    ).fetchall()
    today_record = next(
        (row for row in attendance if row["attendance_date"] == today), None
    )
    conn.close()
    return render_template(
        "my_attendance.html",
        attendance=attendance,
        today_record=today_record,
        today=today,
    )


@demo_tools.route("/my_leave", methods=["GET", "POST"])
@require_roles("TEACHER")
def my_leave():
    teacher_id = session.get("teacher_id")
    if not teacher_id:
        abort(403)
    if request.method == "POST":
        require_csrf_token()

    conn = get_connection()
    teacher = conn.execute(
        "SELECT id, school_id FROM teachers WHERE id=?",
        (teacher_id,),
    ).fetchone()
    if teacher is None:
        conn.close()
        abort(404)

    if request.method == "POST":
        leave_type = request.form.get("leave_type", "")
        start = request.form.get("start_date", "")
        end = request.form.get("end_date", "")
        reason = request.form.get("reason", "").strip()
        try:
            start_date = date.fromisoformat(start)
            end_date = date.fromisoformat(end)
        except ValueError:
            conn.close()
            flash("Enter valid leave dates.", "danger")
            return redirect("/my_leave")
        if leave_type not in LEAVE_TYPES or end_date < start_date or not reason:
            conn.close()
            flash("Check the leave type, dates, and reason, then try again.", "danger")
            return redirect("/my_leave")
        if len(reason) > 1000:
            conn.close()
            flash("The reason must be 1,000 characters or fewer.", "danger")
            return redirect("/my_leave")
        conn.execute(
            """
            INSERT INTO teacher_leave
            (teacher_id, school_id, leave_type, start_date, end_date, reason)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (teacher_id, teacher["school_id"], leave_type, start, end, reason),
        )
        conn.commit()
        conn.close()
        flash("Leave request submitted for approval.", "success")
        return redirect("/my_leave")

    requests = conn.execute(
        """
        SELECT leave_type, start_date, end_date, reason, status, remarks, created_at
        FROM teacher_leave WHERE teacher_id=?
        ORDER BY created_at DESC, id DESC
        """,
        (teacher_id,),
    ).fetchall()
    conn.close()
    return render_template("my_leave.html", requests=requests, leave_types=LEAVE_TYPES)


@demo_tools.route("/leave_requests")
@require_roles("SUBEB", "LGEA", "HEADTEACHER")
def leave_requests():
    conn = get_connection()
    scope, params = leave_scope_sql(session["role"])
    requests = conn.execute(
        f"""
        SELECT tl.*, t.fullname, t.staff_number, s.school_name, l.lgea_name
        FROM teacher_leave tl
        JOIN teachers t ON t.id=tl.teacher_id
        JOIN schools s ON s.id=tl.school_id
        JOIN lgeas l ON l.id=s.lgea_id
        WHERE {scope}
        ORDER BY CASE tl.status WHEN 'Pending' THEN 0 ELSE 1 END,
                 tl.created_at DESC, tl.id DESC
        """,
        params,
    ).fetchall()
    conn.close()
    return render_template("leave_requests.html", requests=requests)


@demo_tools.route("/leave_requests/<int:request_id>/decision", methods=["POST"])
@require_roles("SUBEB", "LGEA", "HEADTEACHER")
def decide_leave(request_id):
    require_csrf_token()
    status = request.form.get("status")
    if status not in ("Approved", "Rejected"):
        abort(400)

    conn = get_connection()
    scope, params = leave_scope_sql(session["role"])
    leave_request = conn.execute(
        f"""
        SELECT tl.id
        FROM teacher_leave tl
        JOIN schools s ON s.id=tl.school_id
        WHERE tl.id=? AND {scope}
        """,
        (request_id,) + params,
    ).fetchone()
    if leave_request is None:
        conn.close()
        abort(404)
    result = conn.execute(
        """
        UPDATE teacher_leave
        SET status=?, approved_by=?, approval_date=?, remarks=?
        WHERE id=? AND status='Pending'
        """,
        (
            status,
            session["user_id"],
            date.today().isoformat(),
            request.form.get("remarks", "").strip()[:1000],
            request_id,
        ),
    )
    if result.rowcount != 1:
        conn.close()
        flash("This request is no longer pending.", "warning")
        return redirect("/leave_requests")
    conn.commit()
    conn.close()
    flash("Leave request decision saved.", "success")
    return redirect("/leave_requests")


@demo_tools.route("/school_issues", methods=["GET", "POST"])
@require_roles("SUBEB", "LGEA", "HEADTEACHER", "TEACHER")
def school_issues():
    if request.method == "POST":
        require_csrf_token()
    conn = get_connection()
    ensure_issue_table(conn)
    role = session["role"]

    if request.method == "POST":
        category = request.form.get("category", "")
        severity = request.form.get("severity", "")
        title = request.form.get("title", "").strip()
        details = request.form.get("details", "").strip()

        if role in ("TEACHER", "HEADTEACHER"):
            school_id = session.get("school_id")
        else:
            school_id = request.form.get("school_id", type=int)

        school = conn.execute(
            "SELECT id FROM schools WHERE id=?",
            (school_id,),
        ).fetchone()
        if role == "LGEA" and school:
            school = conn.execute(
                "SELECT id FROM schools WHERE id=? AND lgea_id=?",
                (school_id, session.get("lgea_id")),
            ).fetchone()
        if (
            not school
            or category not in ISSUE_CATEGORIES
            or severity not in ("Low", "Medium", "High", "Urgent")
            or not title
            or not details
            or len(title) > 160
            or len(details) > 3000
        ):
            conn.close()
            flash("Complete the report fields with valid values.", "danger")
            return redirect("/school_issues")

        conn.execute(
            """
            INSERT INTO school_issue_reports
            (school_id, reporter_user_id, reporter_name, category, severity,
             title, details)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                school_id,
                session["user_id"],
                session.get("fullname", "School staff"),
                category,
                severity,
                title,
                details,
            ),
        )
        conn.commit()
        conn.close()
        flash("School issue report submitted.", "success")
        return redirect("/school_issues")

    scope, params = issue_scope_sql(role)
    reports = conn.execute(
        f"""
        SELECT r.*, s.school_name, l.lgea_name
        FROM school_issue_reports r
        JOIN schools s ON s.id=r.school_id
        JOIN lgeas l ON l.id=s.lgea_id
        WHERE {scope}
        ORDER BY CASE r.status WHEN 'Open' THEN 0 WHEN 'In Progress' THEN 1 ELSE 2 END,
                 r.created_at DESC, r.id DESC
        """,
        params,
    ).fetchall()
    if role in ("SUBEB", "LGEA"):
        if role == "SUBEB":
            schools = conn.execute(
                "SELECT id, school_name FROM schools ORDER BY school_name"
            ).fetchall()
        else:
            schools = conn.execute(
                "SELECT id, school_name FROM schools WHERE lgea_id=? ORDER BY school_name",
                (session.get("lgea_id"),),
            ).fetchall()
    else:
        schools = []
    conn.close()
    return render_template(
        "school_issues.html",
        reports=reports,
        schools=schools,
        categories=ISSUE_CATEGORIES,
        can_manage=role in ("SUBEB", "LGEA", "HEADTEACHER"),
    )


@demo_tools.route("/school_issues/<int:report_id>/status", methods=["POST"])
@require_roles("SUBEB", "LGEA", "HEADTEACHER")
def update_issue_status(report_id):
    require_csrf_token()
    status = request.form.get("status")
    if status not in ("Open", "In Progress", "Resolved", "Closed"):
        abort(400)

    conn = get_connection()
    ensure_issue_table(conn)
    role = session["role"]
    scope, params = issue_scope_sql(role)
    report = conn.execute(
        f"""
        SELECT r.id
        FROM school_issue_reports r
        JOIN schools s ON s.id=r.school_id
        WHERE r.id=? AND {scope}
        """,
        (report_id,) + params,
    ).fetchone()
    if report is None:
        conn.close()
        abort(404)
    conn.execute(
        "UPDATE school_issue_reports SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?",
        (status, report_id),
    )
    conn.commit()
    conn.close()
    flash("School report status updated.", "success")
    return redirect("/school_issues")


@demo_tools.route("/state_overview")
@require_roles("SUBEB")
def state_overview():
    conn = get_connection()
    has_seeded_schools = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='demo_seeded_schools'"
    ).fetchone()
    if has_seeded_schools:
        lgeas = conn.execute(
            """
            SELECT l.id, l.lgea_name,
                   (SELECT COUNT(*) FROM schools s WHERE s.lgea_id=l.id) AS schools,
                   (SELECT COUNT(*) FROM schools s
                    WHERE s.lgea_id=l.id AND NOT EXISTS
                        (SELECT 1 FROM demo_seeded_schools ds WHERE ds.school_id=s.id)
                   ) AS source_schools,
                   (SELECT COUNT(*) FROM demo_seeded_schools ds
                    WHERE ds.lgea_id=l.id) AS showcase_schools,
                   (SELECT COUNT(*) FROM teachers t JOIN schools s ON s.id=t.school_id
                    WHERE s.lgea_id=l.id) AS teachers,
                   (SELECT COUNT(*) FROM pupils p JOIN schools s ON s.id=p.school_id
                    WHERE s.lgea_id=l.id AND p.status='Active') AS pupils
            FROM lgeas l ORDER BY l.lgea_name
            """
        ).fetchall()
    else:
        lgeas = conn.execute(
            """
            SELECT l.id, l.lgea_name,
                   (SELECT COUNT(*) FROM schools s WHERE s.lgea_id=l.id) AS schools,
                   (SELECT COUNT(*) FROM schools s WHERE s.lgea_id=l.id) AS source_schools,
                   0 AS showcase_schools,
                   (SELECT COUNT(*) FROM teachers t JOIN schools s ON s.id=t.school_id
                    WHERE s.lgea_id=l.id) AS teachers,
                   (SELECT COUNT(*) FROM pupils p JOIN schools s ON s.id=p.school_id
                    WHERE s.lgea_id=l.id AND p.status='Active') AS pupils
            FROM lgeas l ORDER BY l.lgea_name
            """
        ).fetchall()
    seeded = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='demo_seed_meta'"
    ).fetchone()
    if seeded:
        seeded = conn.execute("SELECT 1 FROM demo_seed_meta LIMIT 1").fetchone()
    demo_schools = sum(row["showcase_schools"] for row in lgeas)
    source_school_records = sum(row["source_schools"] for row in lgeas)
    conn.close()
    return render_template(
        "state_overview.html",
        lgeas=lgeas,
        demo_seeded=bool(seeded),
        total_schools=sum(row["schools"] for row in lgeas),
        total_teachers=sum(row["teachers"] for row in lgeas),
        total_pupils=sum(row["pupils"] for row in lgeas),
        demo_schools=demo_schools,
        source_school_records=source_school_records,
    )
