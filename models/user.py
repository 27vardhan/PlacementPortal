from flask_login import UserMixin
from werkzeug.security import generate_password_hash
from .db import get_db


def create_user_table(cursor):
    # common table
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

    conn   = get_db()
    cursor = conn.cursor()

    existing = cursor.execute(
        "SELECT id FROM user WHERE role = 'admin'"
    ).fetchone()

    if not existing:
        cursor.execute(
            "INSERT INTO user (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            ('Admin', 'admin@iitm.in', generate_password_hash('iitm@123'), 'admin')
        )
        conn.commit()
        print("Admin created → admin@iitm.in / iitm@123")

    conn.close()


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
        conn    = get_db()
        company = conn.execute(
            "SELECT * FROM company WHERE user_id = ?", (self.id,)
        ).fetchone()
        conn.close()
        return company

    def get_student(self):
        conn    = get_db()
        student = conn.execute(
            "SELECT * FROM student WHERE user_id = ?", (self.id,)
        ).fetchone()
        conn.close()
        return student