from flask import Flask
from flask_login import LoginManager
from models.db   import get_db
from models.user import User
from models      import init_db
import os

app = Flask(__name__)

# ── Configuration ──────────────────────────────────────────
app.config['SECRET_KEY']    = 'placement-portal-secret-2024'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# ── Flask-Login setup ─────────────────────────────────────
login_manager = LoginManager(app)
login_manager.login_view             = 'auth.login'
login_manager.login_message          = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    """
    Flask-Login calls this automatically on every request
    to reload the logged-in user from the database using their id.
    """
    conn = get_db()
    row  = conn.execute(
        "SELECT * FROM user WHERE id = ?", (user_id,)
    ).fetchone()
    conn.close()
    return User(row) if row else None


# ── Register Blueprints (one per role) ───────────────────
from routes.auth    import auth_bp
from routes.admin   import admin_bp
from routes.company import company_bp
from routes.student import student_bp

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp,   url_prefix='/admin')
app.register_blueprint(company_bp, url_prefix='/company')
app.register_blueprint(student_bp, url_prefix='/student')

# ── Initialize DB and upload folder on startup ────────────
with app.app_context():
    init_db()
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

if __name__ == '__main__':
    app.run(debug=True)