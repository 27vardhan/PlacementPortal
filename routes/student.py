from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from models.db import get_db
from functools import wraps
from werkzeug.utils import secure_filename
import os

student_bp      = Blueprint('student', __name__)
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def student_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return login_required(decorated)


@student_bp.route('/dashboard')
@student_required
def dashboard():
    conn    = get_db()
    student = conn.execute("SELECT * FROM student WHERE user_id=?", (current_user.id,)).fetchone()

    approved_drives = conn.execute(
        """SELECT d.*, c.company_name FROM placement_drive d
           JOIN company c ON d.company_id=c.id
           WHERE d.status='approved' ORDER BY d.id DESC"""
    ).fetchall()

    my_applications = conn.execute(
        """SELECT a.*, d.job_title, c.company_name FROM application a
           JOIN placement_drive d ON a.drive_id  =d.id
           JOIN company        c ON d.company_id =c.id
           WHERE a.student_id=? ORDER BY a.applied_on DESC""",
        (student['id'],)
    ).fetchall()

    applied_drive_ids = {row['drive_id'] for row in my_applications}
    conn.close()
    return render_template('student/dashboard.html',
                           student=student,
                           approved_drives=approved_drives,
                           my_applications=my_applications,
                           applied_drive_ids=applied_drive_ids)


@student_bp.route('/apply/<int:drive_id>')
@student_required
def apply(drive_id):
    conn    = get_db()
    student = conn.execute("SELECT * FROM student WHERE user_id=?", (current_user.id,)).fetchone()
    drive   = conn.execute("SELECT * FROM placement_drive WHERE id=?", (drive_id,)).fetchone()

    if not drive or drive['status'] != 'approved':
        conn.close()
        flash('This drive is not open for applications.', 'danger')
        return redirect(url_for('student.dashboard'))

    if conn.execute(
        "SELECT id FROM application WHERE student_id=? AND drive_id=?",
        (student['id'], drive_id)
    ).fetchone():
        conn.close()
        flash('You have already applied to this drive.', 'warning')
        return redirect(url_for('student.dashboard'))

    conn.execute(
        "INSERT INTO application (student_id, drive_id) VALUES (?, ?)",
        (student['id'], drive_id)
    )
    conn.commit()
    conn.close()
    flash(f"Successfully applied for {drive['job_title']}!", 'success')
    return redirect(url_for('student.dashboard'))


@student_bp.route('/applications')
@student_required
def my_applications():
    conn    = get_db()
    student = conn.execute("SELECT * FROM student WHERE user_id=?", (current_user.id,)).fetchone()
    applications = conn.execute(
        """SELECT a.*, d.job_title, d.location, d.salary, c.company_name
           FROM application a
           JOIN placement_drive d ON a.drive_id  =d.id
           JOIN company        c ON d.company_id =c.id
           WHERE a.student_id=? ORDER BY a.applied_on DESC""",
        (student['id'],)
    ).fetchall()
    conn.close()
    return render_template('student/applications.html', applications=applications)


@student_bp.route('/drive/<int:drive_id>')
@student_required
def drive_detail(drive_id):
    conn    = get_db()
    student = conn.execute("SELECT * FROM student WHERE user_id=?", (current_user.id,)).fetchone()
    drive   = conn.execute(
        """SELECT d.*, c.company_name, c.website, c.description AS company_desc
           FROM placement_drive d JOIN company c ON d.company_id=c.id WHERE d.id=?""",
        (drive_id,)
    ).fetchone()
    if not drive:
        conn.close()
        flash('Drive not found.', 'danger')
        return redirect(url_for('student.dashboard'))
    already_applied = conn.execute(
        "SELECT id FROM application WHERE student_id=? AND drive_id=?",
        (student['id'], drive_id)
    ).fetchone() is not None
    conn.close()
    return render_template('student/drive_detail.html', drive=drive, already_applied=already_applied)


@student_bp.route('/profile/edit', methods=['GET', 'POST'])
@student_required
def edit_profile():
    conn    = get_db()
    student = conn.execute("SELECT * FROM student WHERE user_id=?", (current_user.id,)).fetchone()

    if request.method == 'POST':
        cgpa            = request.form.get('cgpa', '').strip()
        resume_filename = student['resume']

        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"resume_{student['id']}_{file.filename}")
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                resume_filename = filename

        conn.execute(
            "UPDATE student SET roll_no=?, branch=?, cgpa=?, phone=?, resume=? WHERE user_id=?",
            (request.form.get('roll_no') or None,
             request.form.get('branch')  or None,
             float(cgpa) if cgpa else None,
             request.form.get('phone')   or None,
             resume_filename, current_user.id)
        )
        conn.execute("UPDATE user SET name=? WHERE id=?",
                     (request.form.get('name'), current_user.id))
        conn.commit()
        conn.close()
        flash('Profile updated.', 'success')
        return redirect(url_for('student.dashboard'))

    conn.close()
    return render_template('student/edit_profile.html', student=student)