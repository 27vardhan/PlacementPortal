from models.db          import get_db
from models.user        import create_user_table,        seed_admin
from models.company     import create_company_table
from models.student     import create_student_table
from models.drive       import create_drive_table
from models.application import create_application_table


def init_db():
    """
    Creates all database tables and seeds the admin.
    Called once when the Flask app starts in app.py.
    """
    conn   = get_db()
    cursor = conn.cursor()

    # Tables must be created in this order
    # because foreign keys reference earlier tables
    create_user_table(cursor)           # no dependencies
    create_company_table(cursor)        # depends on user
    create_student_table(cursor)        # depends on user
    create_drive_table(cursor)          # depends on company
    create_application_table(cursor)    # depends on student + drive

    conn.commit()
    conn.close()

    # Seed admin after tables exist
    seed_admin()