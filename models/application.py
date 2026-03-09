def create_application_table(cursor):
    """
    Creates the application table.
    Records every student application to a placement drive.

    Key constraint: UNIQUE(student_id, drive_id)
    This means the same student CANNOT apply to the same drive twice.
    The database itself blocks duplicate applications — not just the code.

    status flow: applied → shortlisted → selected / rejected
    applied_on is automatically set to current datetime when row is created.
    """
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