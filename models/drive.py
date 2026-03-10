def create_drive_table(cursor):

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