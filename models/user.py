from flask_login import UserMixin
from werkzeug.security import generate_password_hash
from .db import get_db


def create_user_table(cursor):
    """
    Creates the user table.
    This is the shared login table for admin, company, and student.
    """
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            email         TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            role          TEXT    NOT NULL CHECK(role IN ('admin', 'company', 'student')),
            is_active     INTEGER NOT NULL DEFAULT 1
        )
    ''')


def seed_admin():
    """
    Creates the default admin account if it doesn't already exist.
    Admin is pre-existing in the system — no registration allowed for admin.
    """
    conn   = get_db()
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT id FROM user WHERE role = 'admin'"
    ).fetchone()

    if not existing:
        cursor.execute(
            "INSERT INTO user (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ('Admin', 'admin@portal.com', generate_password_hash('admin123'), 'admin')
        )
        conn.commit()
        print("Admin created → admin@portal.com / admin123")

    conn.close()


# ─────────────────────────────────────────────────────────
# User class — required by Flask-Login to manage sessions
# Flask-Login cannot work with raw sqlite3 rows directly,
# so we wrap the row into this class
# ─────────────────────────────────────────────────────────
class User(UserMixin):
    def __init__(self, row):
        self.id      = row['id']
        self.name    = row['name']
        self.email   = row['email']
        self.role    = row['role']
        self._active = bool(row['is_active'])

    @property
    def is_active(self):
        return self._active

    def get_company(self):
        """Fetch linked company profile for this user."""
        conn    = get_db()
        company = conn.execute(
            "SELECT * FROM company WHERE user_id = ?", (self.id,)
        ).fetchone()
        conn.close()
        return company

    def get_student(self):
        """Fetch linked student profile for this user."""
        conn    = get_db()
        student = conn.execute(
            "SELECT * FROM student WHERE user_id = ?", (self.id,)
        ).fetchone()
        conn.close()
        return student