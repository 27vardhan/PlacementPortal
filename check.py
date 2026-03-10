import sqlite3

conn = sqlite3.connect('database.db')
conn.row_factory = sqlite3.Row

users = conn.execute("SELECT id, name, email, role FROM user").fetchall()

for u in users:
    print(f"id={u['id']} | name={u['name']} | email={u['email']} | role={u['role']}")

conn.close()