def create_company_table(cursor):
    """
    Creates the company table.
    Each company is linked to a user account via user_id (foreign key).
    approval_status starts as 'pending' until admin approves.
    """
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS company (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            company_name    TEXT    NOT NULL,
            hr_contact      TEXT,
            website         TEXT,
            description     TEXT,
            approval_status TEXT    NOT NULL DEFAULT 'pending'
                            CHECK(approval_status IN ('pending', 'approved', 'rejected')),
            FOREIGN KEY (user_id) REFERENCES user(id)
        )
    ''')