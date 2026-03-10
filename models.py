# import sqlite3
# from flask_login import UserMixin
# from werkzeug.security import generate_password_hash
# DATABASE = 'database.db'
# # ── Get a database connection ─────────────────────────────
# def get_db():
#     conn = sqlite3.connect(DATABASE)
#     conn.row_factory = sqlite3.Row   # lets you access columns by name: row['email']
#     return conn

# # ── Create all tables on first run ────────────────────────
# def init_db():
#     conn = get_db()
#     cursor = conn.cursor()

#     cursor.executescript('''

#         CREATE TABLE IF NOT EXISTS user (
#             id            INTEGER PRIMARY KEY AUTOINCREMENT,
#             name          TEXT NOT NULL,
#             email         TEXT UNIQUE NOT NULL,
#             password_hash TEXT NOT NULL,
#             role          TEXT NOT NULL,
#             is_active     INTEGER DEFAULT 1
#         );

#         CREATE TABLE IF NOT EXISTS company (
#             id              INTEGER PRIMARY KEY AUTOINCREMENT,
#             user_id         INTEGER NOT NULL,
#             company_name    TEXT NOT NULL,
#             hr_contact      TEXT,
#             website         TEXT,
#             description     TEXT,
#             approval_status TEXT DEFAULT 'pending',
#             FOREIGN KEY (user_id) REFERENCES user(id)
#         );

#         CREATE TABLE IF NOT EXISTS student (
#             id      INTEGER PRIMARY KEY AUTOINCREMENT,
#             user_id INTEGER NOT NULL,
#             roll_no TEXT UNIQUE,
#             branch  TEXT,
#             cgpa    REAL,
#             phone   TEXT,
#             resume  TEXT,
#             FOREIGN KEY (user_id) REFERENCES user(id)
#         );

#         CREATE TABLE IF NOT EXISTS placement_drive (
#             id              INTEGER PRIMARY KEY AUTOINCREMENT,
#             company_id      INTEGER NOT NULL,
#             job_title       TEXT NOT NULL,
#             job_description TEXT,
#             eligibility     TEXT,
#             deadline        TEXT,
#             location        TEXT,
#             salary          TEXT,
#             status          TEXT DEFAULT 'pending',
#             FOREIGN KEY (company_id) REFERENCES company(id)
#         );

#         CREATE TABLE IF NOT EXISTS application (
#             id         INTEGER PRIMARY KEY AUTOINCREMENT,
#             student_id INTEGER NOT NULL,
#             drive_id   INTEGER NOT NULL,
#             applied_on TEXT DEFAULT (datetime('now')),
#             status     TEXT DEFAULT 'applied',
#             FOREIGN KEY (student_id) REFERENCES student(id),
#             FOREIGN KEY (drive_id)   REFERENCES placement_drive(id),
#             UNIQUE(student_id, drive_id)
#         );

#     ''')

#     conn.commit()

#     # ── Seed admin if not exists ──────────────────────────
#     existing = cursor.execute("SELECT id FROM user WHERE role = 'admin'").fetchone()
#     if not existing:
#         cursor.execute(
#             "INSERT INTO user (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
#             ('Admin', 'admin@portal.com', generate_password_hash('admin123'), 'admin')
#         )
#         conn.commit()
#         print("Admin created → admin@portal.com / admin123")

#     conn.close()
# # ── User class for Flask-Login ────────────────────────────
# # Flask-Login needs a User object — we build it manually from a db row
# class User(UserMixin):
#     def __init__(self, row):
#         self.id        = row['id']
#         self.name      = row['name']
#         self.email     = row['email']
#         self.role      = row['role']
#         self._active   = bool(row['is_active'])

#     @property
#     def is_active(self):
#         return self._active

#     # Helper: load company details if this user is a company
#     def get_company(self):
#         conn = get_db()
#         company = conn.execute(
#             "SELECT * FROM company WHERE user_id = ?", (self.id,)
#         ).fetchone()
#         conn.close()
#         return company

#     # Helper: load student details if this user is a student
#     def get_student(self):
#         conn = get_db()
#         student = conn.execute(
#             "SELECT * FROM student WHERE user_id = ?", (self.id,)
#         ).fetchone()
#         conn.close()
#         return student