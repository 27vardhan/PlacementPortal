def create_drive_table(cursor):
    """
    Creates the placement_drive table.
    Each drive is posted by a company (linked via company_id).
    status starts as 'pending' — admin must approve before students can see it.
    Once approved, students can apply.
    Company can close a drive at any time.
    """
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS placement_drive (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id      INTEGER NOT NULL,
            job_title       TEXT    NOT NULL,
            job_description TEXT,
            eligibility     TEXT,
            deadline        TEXT,
            location        TEXT,
            salary          TEXT,
            status          TEXT    NOT NULL DEFAULT 'pending'
                            CHECK(status IN ('pending', 'approved', 'rejected', 'closed')),
            FOREIGN KEY (company_id) REFERENCES company(id)
        )
    ''')