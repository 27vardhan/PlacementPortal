import sqlite3

# The single database file for the entire app
DATABASE = 'placement.db'


def get_db():
    """
    Opens and returns a connection to the SQLite database.
    row_factory lets us access columns by name: row['email']
    instead of by index: row[2]
    Called every time any route needs to talk to the database.
    """
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # enforce relationships between tables
    return conn