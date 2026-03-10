from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models.db   import get_db
from models.user import User
import re

auth_bp = Blueprint('auth', __name__)


# routes to home page
@auth_bp.route('/')
def home():
    if current_user.is_authenticated:
        return redirect(url_for(f'{current_user.role}.dashboard'))
    return redirect(url_for('auth.login'))


# login page
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth.home'))

    if request.method == 'POST':
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')

        conn = get_db()
        row  = conn.execute(
            "SELECT * FROM user WHERE email = ?", (email,)
        ).fetchone()

        if not row or not check_password_hash(row['password_hash'], password):
            conn.close()
            flash('Invalid email or password.', 'danger')
            return render_template('login.html')

        if not row['is_active']:
            conn.close()
            flash('Your account has been deactivated. Contact admin.', 'danger')
            return render_template('login.html')

        if row['role'] == 'company':
            company = conn.execute(
                "SELECT approval_status FROM company WHERE user_id = ?", (row['id'],)
            ).fetchone()
            conn.close()
            if company and company['approval_status'] == 'pending':
                flash('Your company registration is pending admin approval.', 'warning')
                return render_template('login.html')
            if company and company['approval_status'] == 'rejected':
                flash('Your company registration was rejected. Contact admin.', 'danger')
                return render_template('login.html')
        else:
            conn.close()

        user = User(row)
        login_user(user)
        flash(f'Welcome back, {user.name}!', 'success')
        return redirect(url_for(f'{user.role}.dashboard'))

    return render_template('login.html')


# student registration
@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':
        name     = request.form.get('name', '').strip()
        email    = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        roll_no  = request.form.get('roll_no', '').strip()
        branch   = request.form.get('branch', '').strip()
        cgpa     = request.form.get('cgpa', '').strip()
        phone    = request.form.get('phone', '').strip()

        # backend validate
        if not name or len(name) < 3:
            flash('Full name must be at least 3 characters.', 'danger')
            return render_template('register_student.html')
        if not re.match(r'^[A-Za-z ]{3,100}$', name):
            flash('Name must contain letters and spaces only.', 'danger')
            return render_template('register_student.html')

        if not email:
            flash('Email is required.', 'danger')
            return render_template('register_student.html')
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w{2,}$', email):
            flash('Enter a valid email address.', 'danger')
            return render_template('register_student.html')

        if not password or len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('register_student.html')

        if phone:
            if not re.match(r'^[0-9]{10}$', phone):
                flash('Phone number must be exactly 10 digits with no spaces or symbols.', 'danger')
                return render_template('register_student.html')

        if cgpa:
            try:
                cgpa_val = float(cgpa)
                if cgpa_val < 0.0 or cgpa_val > 10.0:
                    flash('CGPA must be between 0.00 and 10.00.', 'danger')
                    return render_template('register_student.html')
            except ValueError:
                flash('CGPA must be a valid number.', 'danger')
                return render_template('register_student.html')

        if roll_no:
            if not re.match(r'^[A-Za-z0-9]{3,20}$', roll_no):
                flash('Roll number must be alphanumeric (3–20 characters).', 'danger')
                return render_template('register_student.html')

        # db checks
        conn = get_db()

        if conn.execute("SELECT id FROM user WHERE email = ?", (email,)).fetchone():
            conn.close()
            flash('This email is already registered.', 'danger')
            return render_template('register_student.html')

        if roll_no and conn.execute(
            "SELECT id FROM student WHERE roll_no = ?", (roll_no,)
        ).fetchone():
            conn.close()
            flash('This roll number is already registered.', 'danger')
            return render_template('register_student.html')

        # db insertion
        cursor  = conn.execute(
            "INSERT INTO user (name, email, password_hash, role) VALUES (?, ?, ?, 'student')",
            (name, email, generate_password_hash(password))
        )
        user_id = cursor.lastrowid

        conn.execute(
            "INSERT INTO student (user_id, roll_no, branch, cgpa, phone) VALUES (?, ?, ?, ?, ?)",
            (user_id,
             roll_no  or None,
             branch   or None,
             float(cgpa) if cgpa else None,
             phone    or None)
        )
        conn.commit()
        conn.close()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('register_student.html')


# company registration
@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        name         = request.form.get('name', '').strip()
        email        = request.form.get('email', '').strip()
        password     = request.form.get('password', '')
        company_name = request.form.get('company_name', '').strip()
        hr_contact   = request.form.get('hr_contact', '').strip()
        website      = request.form.get('website', '').strip()
        description  = request.form.get('description', '').strip()

        # backend validate
        if not name or len(name) < 3:
            flash('HR contact name must be at least 3 characters.', 'danger')
            return render_template('register_company.html')
        if not re.match(r'^[A-Za-z ]{3,100}$', name):
            flash('Name must contain letters and spaces only.', 'danger')
            return render_template('register_company.html')

        if not email:
            flash('Email is required.', 'danger')
            return render_template('register_company.html')
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w{2,}$', email):
            flash('Enter a valid email address.', 'danger')
            return render_template('register_company.html')

        if not password or len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('register_company.html')

        if not company_name or len(company_name) < 2:
            flash('Company name must be at least 2 characters.', 'danger')
            return render_template('register_company.html')

        if hr_contact:
            if not re.match(r'^[0-9]{10}$', hr_contact):
                flash('HR contact number must be exactly 10 digits with no spaces or symbols.', 'danger')
                return render_template('register_company.html')

        if website:
            if not re.match(r'^https?://', website):
                flash('Website must start with http:// or https://', 'danger')
                return render_template('register_company.html')

        if description and len(description) > 500:
            flash('Company description cannot exceed 500 characters.', 'danger')
            return render_template('register_company.html')

        # db check
        conn = get_db()

        if conn.execute("SELECT id FROM user WHERE email = ?", (email,)).fetchone():
            conn.close()
            flash('This email is already registered.', 'danger')
            return render_template('register_company.html')

        # db inserton
        cursor  = conn.execute(
            "INSERT INTO user (name, email, password_hash, role) VALUES (?, ?, ?, 'company')",
            (name, email, generate_password_hash(password))
        )
        user_id = cursor.lastrowid

        conn.execute(
            """INSERT INTO company
               (user_id, company_name, hr_contact, website, description)
               VALUES (?, ?, ?, ?, ?)""",
            (user_id, company_name,
             hr_contact  or None,
             website     or None,
             description or None)
        )
        conn.commit()
        conn.close()

        flash('Registration submitted! Wait for admin approval before logging in.', 'info')
        return redirect(url_for('auth.login'))

    return render_template('register_company.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))