from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models.db import get_db
from functools import wraps

company_bp = Blueprint('company', __name__)


def company_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'company':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.login'))
        company = current_user.get_company()
        if not company or company['approval_status'] != 'approved':
            flash('Your account is pending admin approval.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return login_required(decorated)


@company_bp.route('/dashboard')
@company_required
def dashboard():
    conn    = get_db()
    company = conn.execute("SELECT * FROM company WHERE user_id=?", (current_user.id,)).fetchone()
    drives  = conn.execute(
        """SELECT d.*,
                  (SELECT COUNT(*) FROM application WHERE drive_id=d.id) AS applicant_count
           FROM placement_drive d WHERE d.company_id=? ORDER BY d.id DESC""",
        (company['id'],)
    ).fetchall()
    conn.close()
    return render_template('company/dashboard.html', company=company, drives=drives)


@company_bp.route('/drive/create', methods=['GET', 'POST'])
@company_required
def create_drive():
    if request.method == 'POST':
        job_title = request.form.get('job_title', '').strip()
        if not job_title:
            flash('Job title is required.', 'danger')
            return render_template('company/create_drive.html')

        conn    = get_db()
        company = conn.execute("SELECT id FROM company WHERE user_id=?", (current_user.id,)).fetchone()
        conn.execute(
            """INSERT INTO placement_drive
               (company_id, job_title, job_description, eligibility, deadline, location, salary, status)
               VALUES (?, ?, ?, ?, ?, ?, ?, 'pending')""",
            (company['id'],
             job_title,
             request.form.get('job_description') or None,
             request.form.get('eligibility')     or None,
             request.form.get('deadline')        or None,
             request.form.get('location')        or None,
             request.form.get('salary')          or None)
        )
        conn.commit()
        conn.close()
        flash('Drive submitted for admin approval!', 'success')
        return redirect(url_for('company.dashboard'))
    return render_template('company/create_drive.html')


@company_bp.route('/drive/<int:drive_id>/edit', methods=['GET', 'POST'])
@company_required
def edit_drive(drive_id):
    conn    = get_db()
    company = conn.execute("SELECT id FROM company WHERE user_id=?", (current_user.id,)).fetchone()
    drive   = conn.execute("SELECT * FROM placement_drive WHERE id=?", (drive_id,)).fetchone()

    if not drive or drive['company_id'] != company['id']:
        conn.close()
        flash('Access denied.', 'danger')
        return redirect(url_for('company.dashboard'))

    if request.method == 'POST':
        job_title = request.form.get('job_title', '').strip()
        if not job_title:
            flash('Job title is required.', 'danger')
            return render_template('company/edit_drive.html', drive=drive)

        conn.execute(
            """UPDATE placement_drive
               SET job_title=?, job_description=?, eligibility=?,
                   deadline=?, location=?, salary=?, status='pending'
               WHERE id=?""",
            (job_title,
             request.form.get('job_description') or None,
             request.form.get('eligibility')     or None,
             request.form.get('deadline')        or None,
             request.form.get('location')        or None,
             request.form.get('salary')          or None,
             drive_id)
        )
        conn.commit()
        conn.close()
        flash('Drive updated and re-submitted for approval.', 'success')
        return redirect(url_for('company.dashboard'))

    conn.close()
    return render_template('company/edit_drive.html', drive=drive)


@company_bp.route('/drive/<int:drive_id>/close')
@company_required
def close_drive(drive_id):
    conn    = get_db()
    company = conn.execute("SELECT id FROM company WHERE user_id=?", (current_user.id,)).fetchone()
    drive   = conn.execute("SELECT * FROM placement_drive WHERE id=?", (drive_id,)).fetchone()
    if not drive or drive['company_id'] != company['id']:
        conn.close()
        flash('Access denied.', 'danger')
        return redirect(url_for('company.dashboard'))
    conn.execute("UPDATE placement_drive SET status='closed' WHERE id=?", (drive_id,))
    conn.commit()
    conn.close()
    flash('Drive closed.', 'info')
    return redirect(url_for('company.dashboard'))


@company_bp.route('/drive/<int:drive_id>/delete')
@company_required
def delete_drive(drive_id):
    conn    = get_db()
    company = conn.execute("SELECT id FROM company WHERE user_id=?", (current_user.id,)).fetchone()
    drive   = conn.execute("SELECT * FROM placement_drive WHERE id=?", (drive_id,)).fetchone()
    if not drive or drive['company_id'] != company['id']:
        conn.close()
        flash('Access denied.', 'danger')
        return redirect(url_for('company.dashboard'))
    conn.execute("DELETE FROM application WHERE drive_id=?", (drive_id,))
    conn.execute("DELETE FROM placement_drive WHERE id=?", (drive_id,))
    conn.commit()
    conn.close()
    flash('Drive deleted.', 'danger')
    return redirect(url_for('company.dashboard'))


@company_bp.route('/drive/<int:drive_id>/applicants')
@company_required
def view_applicants(drive_id):
    conn    = get_db()
    company = conn.execute("SELECT id FROM company WHERE user_id=?", (current_user.id,)).fetchone()
    drive   = conn.execute("SELECT * FROM placement_drive WHERE id=?", (drive_id,)).fetchone()
    if not drive or drive['company_id'] != company['id']:
        conn.close()
        flash('Access denied.', 'danger')
        return redirect(url_for('company.dashboard'))
    applicants = conn.execute(
        """SELECT a.*, u.name AS student_name, u.email AS student_email,
                  s.roll_no, s.branch, s.cgpa, s.phone, s.resume
           FROM application a
           JOIN student s ON a.student_id=s.id
           JOIN user    u ON s.user_id   =u.id
           WHERE a.drive_id=? ORDER BY a.applied_on""",
        (drive_id,)
    ).fetchall()
    conn.close()
    return render_template('company/applicants.html', drive=drive, applicants=applicants)


@company_bp.route('/application/<int:app_id>/update', methods=['POST'])
@company_required
def update_application(app_id):
    new_status = request.form.get('status', '')
    if new_status in ['applied', 'shortlisted', 'selected', 'rejected']:
        conn = get_db()
        conn.execute("UPDATE application SET status=? WHERE id=?", (new_status, app_id))
        conn.commit()
        conn.close()
        flash('Status updated.', 'success')
    return redirect(request.referrer or url_for('company.dashboard'))


@company_bp.route('/profile/edit', methods=['GET', 'POST'])
@company_required
def edit_profile():
    conn    = get_db()
    company = conn.execute("SELECT * FROM company WHERE user_id=?", (current_user.id,)).fetchone()
    if request.method == 'POST':
        conn.execute(
            "UPDATE company SET company_name=?, hr_contact=?, website=?, description=? WHERE user_id=?",
            (request.form.get('company_name'),
             request.form.get('hr_contact')  or None,
             request.form.get('website')     or None,
             request.form.get('description') or None,
             current_user.id)
        )
        conn.execute("UPDATE user SET name=? WHERE id=?",
                     (request.form.get('name'), current_user.id))
        conn.commit()
        conn.close()
        flash('Profile updated.', 'success')
        return redirect(url_for('company.dashboard'))
    conn.close()
    return render_template('company/edit_profile.html', company=company)