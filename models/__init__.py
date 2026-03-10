from models.db          import get_db
from models.user        import create_user_table,        seed_admin
from models.company     import create_company_table
from models.student     import create_student_table
from models.drive       import create_drive_table
from models.application import create_application_table


def init_db():

    conn   = get_db()
    cursor = conn.cursor()

    create_user_table(cursor)
    create_company_table(cursor)
    create_student_table(cursor)
    create_drive_table(cursor)
    create_application_table(cursor)

    conn.commit()
    conn.close()

    seed_admin()