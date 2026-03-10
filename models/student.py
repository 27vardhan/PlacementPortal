def create_student_table(cursor):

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