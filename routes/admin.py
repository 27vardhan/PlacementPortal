from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.db import get_db
from functools import wraps

admin_bp = Blueprint('admin', __name__)


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admins only.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return login_required(decorated)


@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    conn  = get_db()
    stats = {
        'total_students'     : conn.execute("SELECT COUNT(*) FROM student").fetchone()[0],
        'total_companies'    : conn.execute("SELECT COUNT(*) FROM company").fetchone()[0],
        'total_drives'       : conn.execute("SELECT COUNT(*) FROM placement_drive").fetchone()[0],
        'total_applications' : conn.execute("SELECT COUNT(*) FROM application").fetchone()[0],
        'pending_companies'  : conn.execute("SELECT COUNT(*) FROM company WHERE approval_status='pending'").fetchone()[0],
        'pending_drives'     : conn.execute("SELECT COUNT(*) FROM placement_drive WHERE status='pending'").fetchone()[0],
        'selected_students'  : conn.execute("SELECT COUNT(*) FROM application WHERE status='selected'").fetchone()[0],
    }
    conn.close()
    return render_template('admin/dashboard.html', stats=stats)


@admin_bp.route('/companies')
@admin_required
def companies():
    search = request.args.get('search', '').strip()
    conn   = get_db()
    if search:
        rows = conn.execute(
            """SELECT c.*, u.name AS hr_name, u.email, u.is_active
               FROM company c JOIN user u ON c.user_id = u.id
               WHERE c.company_name LIKE ? ORDER BY c.id DESC""",
            (f'%{search}%',)
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT c.*, u.name AS hr_name, u.email, u.is_active
               FROM company c JOIN user u ON c.user_id = u.id
               ORDER BY c.id DESC"""
        ).fetchall()
    conn.close()
    return render_template('admin/companies.html', companies=rows, search=search)


@admin_bp.route('/company/<int:company_id>/approve')
@admin_required
def approve_company(company_id):
    conn = get_db()
    conn.execute("UPDATE company SET approval_status='approved' WHERE id=?", (company_id,))
    conn.commit()
    conn.close()
    flash('Company approved.', 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/reject')
@admin_required
def reject_company(company_id):
    conn = get_db()
    conn.execute("UPDATE company SET approval_status='rejected' WHERE id=?", (company_id,))
    conn.commit()
    conn.close()
    flash('Company rejected.', 'warning')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/blacklist')
@admin_required
def blacklist_company(company_id):
    conn = get_db()
    row  = conn.execute("SELECT user_id FROM company WHERE id=?", (company_id,)).fetchone()
    if row:
        conn.execute("UPDATE user SET is_active=0 WHERE id=?", (row['user_id'],))
        conn.commit()
    conn.close()
    flash('Company blacklisted.', 'danger')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/activate')
@admin_required
def activate_company(company_id):
    conn = get_db()
    row  = conn.execute("SELECT user_id FROM company WHERE id=?", (company_id,)).fetchone()
    if row:
        conn.execute("UPDATE user SET is_active=1 WHERE id=?", (row['user_id'],))
        conn.commit()
    conn.close()
    flash('Company activated.', 'success')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/company/<int:company_id>/delete')
@admin_required
def delete_company(company_id):
    conn   = get_db()
    row    = conn.execute("SELECT user_id FROM company WHERE id=?", (company_id,)).fetchone()
    drives = conn.execute("SELECT id FROM placement_drive WHERE company_id=?", (company_id,)).fetchall()
    if row:
        for drive in drives:
            conn.execute("DELETE FROM application WHERE drive_id=?", (drive['id'],))
        conn.execute("DELETE FROM placement_drive WHERE company_id=?", (company_id,))
        conn.execute("DELETE FROM company WHERE id=?", (company_id,))
        conn.execute("DELETE FROM user WHERE id=?", (row['user_id'],))
        conn.commit()
    conn.close()
    flash('Company deleted.', 'danger')
    return redirect(url_for('admin.companies'))


@admin_bp.route('/students')
@admin_required
def students():
    search = request.args.get('search', '').strip()
    conn   = get_db()
    if search:
        rows = conn.execute(
            """SELECT s.*, u.name AS uname, u.email, u.is_active
               FROM student s JOIN user u ON s.user_id = u.id
               WHERE u.name LIKE ? OR s.roll_no LIKE ? OR u.email LIKE ?
               ORDER BY s.id DESC""",
            (f'%{search}%', f'%{search}%', f'%{search}%')
        ).fetchall()
    else:
        rows = conn.execute(
            """SELECT s.*, u.name AS uname, u.email, u.is_active
               FROM student s JOIN user u ON s.user_id = u.id
               ORDER BY s.id DESC"""
        ).fetchall()
    conn.close()
    return render_template('admin/students.html', students=rows, search=search)


@admin_bp.route('/student/<int:student_id>/blacklist')
@admin_required
def blacklist_student(student_id):
    conn = get_db()
    row  = conn.execute("SELECT user_id FROM student WHERE id=?", (student_id,)).fetchone()
    if row:
        conn.execute("UPDATE user SET is_active=0 WHERE id=?", (row['user_id'],))
        conn.commit()
    conn.close()
    flash('Student blacklisted.', 'danger')
    return redirect(url_for('admin.students'))


@admin_bp.route('/student/<int:student_id>/activate')
@admin_required
def activate_student(student_id):
    conn = get_db()
    row  = conn.execute("SELECT user_id FROM student WHERE id=?", (student_id,)).fetchone()
    if row:
        conn.execute("UPDATE user SET is_active=1 WHERE id=?", (row['user_id'],))
        conn.commit()
    conn.close()
    flash('Student activated.', 'success')
    return redirect(url_for('admin.students'))


@admin_bp.route('/student/<int:student_id>/delete')
@admin_required
def delete_student(student_id):
    conn = get_db()
    row  = conn.execute("SELECT user_id FROM student WHERE id=?", (student_id,)).fetchone()
    if row:
        conn.execute("DELETE FROM application WHERE student_id=?", (student_id,))
        conn.execute("DELETE FROM student WHERE id=?", (student_id,))
        conn.execute("DELETE FROM user WHERE id=?", (row['user_id'],))
        conn.commit()
    conn.close()
    flash('Student deleted.', 'danger')
    return redirect(url_for('admin.students'))


@admin_bp.route('/drives')
@admin_required
def drives():
    conn = get_db()
    rows = conn.execute(
        """SELECT d.*, c.company_name,
                  (SELECT COUNT(*) FROM application WHERE drive_id=d.id) AS applicant_count
           FROM placement_drive d JOIN company c ON d.company_id=c.id
           ORDER BY d.id DESC"""
    ).fetchall()
    conn.close()
    return render_template('admin/drives.html', drives=rows)


@admin_bp.route('/drive/<int:drive_id>/approve')
@admin_required
def approve_drive(drive_id):
    conn = get_db()
    conn.execute("UPDATE placement_drive SET status='approved' WHERE id=?", (drive_id,))
    conn.commit()
    conn.close()
    flash('Drive approved.', 'success')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/drive/<int:drive_id>/reject')
@admin_required
def reject_drive(drive_id):
    conn = get_db()
    conn.execute("UPDATE placement_drive SET status='rejected' WHERE id=?", (drive_id,))
    conn.commit()
    conn.close()
    flash('Drive rejected.', 'warning')
    return redirect(url_for('admin.drives'))


@admin_bp.route('/applications')
@admin_required
def applications():
    conn = get_db()
    rows = conn.execute(
        """SELECT a.*, u.name AS student_name, s.roll_no, s.branch, s.cgpa,
                  d.job_title, c.company_name
           FROM application a
           JOIN student s         ON a.student_id = s.id
           JOIN user u            ON s.user_id    = u.id
           JOIN placement_drive d ON a.drive_id   = d.id
           JOIN company c         ON d.company_id = c.id
           ORDER BY a.applied_on DESC"""
    ).fetchall()
    conn.close()
    return render_template('admin/applications.html', applications=rows)