def create_application_table(cursor):

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS application (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            drive_id   INTEGER NOT NULL,
            applied_on TEXT    NOT NULL DEFAULT (datetime('now')),
            status     TEXT    NOT NULL DEFAULT 'applied'
                       CHECK(status IN ('applied', 'shortlisted', 'selected', 'rejected')),
            FOREIGN KEY (student_id) REFERENCES student(id),
            FOREIGN KEY (drive_id)   REFERENCES placement_drive(id),
            UNIQUE(student_id, drive_id)
        )
    ''')