def create_student_table(cursor):
    """
    Creates the student table.
    Each student is linked to a user account via user_id (foreign key).
    resume stores only the filename of the uploaded file,
    the actual file is saved in static/uploads/.
    """
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS student (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            roll_no TEXT    UNIQUE,
            branch  TEXT,
            cgpa    REAL,
            phone   TEXT,
            resume  TEXT,
            FOREIGN KEY (user_id) REFERENCES user(id)
        )
    ''')