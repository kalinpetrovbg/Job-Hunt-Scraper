import os
from pathlib import Path
from flask import Flask, jsonify, request, session, send_from_directory
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect, generate_csrf
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()
login = LoginManager()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(512), nullable=False)
    skills = db.Column(db.JSON, nullable=False, default=list)

@login.user_loader
def load_user(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None

def create_app(config=None):
    site = Path(__file__).resolve().parent / "site"
    app = Flask(__name__, static_folder=str(site), static_url_path="/assets")
    app.config.update(SECRET_KEY=os.environ.get("JOB_HUNT_SECRET"),
                      SQLALCHEMY_DATABASE_URI="sqlite:///jobhunt.sqlite3",
                      SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SECURE=True,
                      SESSION_COOKIE_SAMESITE="Lax", MAX_CONTENT_LENGTH=6 * 1024 * 1024)
    app.config.update(config or {})
    if not app.secret_key:
        raise RuntimeError("Set JOB_HUNT_SECRET")
    db.init_app(app)
    login.init_app(app)
    CSRFProtect(app)
    limiter = Limiter(get_remote_address, app=app, storage_uri="memory://")
    # Keep a strong reference even when rate limiting is disabled in tests.
    app.extensions["jobhunt_limiter"] = limiter
    with app.app_context():
        db.create_all()

    @login.unauthorized_handler
    def unauthorized():
        return jsonify(error="Login required"), 401

    @app.get("/api/csrf")
    def csrf():
        return jsonify(token=generate_csrf())

    def credentials():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            return "", ""
        username, password = data.get("username"), data.get("password")
        if not isinstance(username, str) or not isinstance(password, str):
            return "", ""
        return username.strip().casefold(), password

    @app.post("/api/register")
    @limiter.limit("5 per minute")
    def register():
        username, password = credentials()
        if not 3 <= len(username) <= 64 or not 8 <= len(password) <= 256:
            return jsonify(error="Invalid username or password length"), 400
        db.session.add(User(username=username, password_hash=generate_password_hash(password, method="pbkdf2:sha256")))
        try:
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            return jsonify(error="Username unavailable"), 409
        return jsonify(ok=True), 201

    @app.post("/api/login")
    @limiter.limit("10 per minute")
    def sign_in():
        username, password = credentials()
        user = User.query.filter_by(username=username).first()
        if not user or not password or len(password) > 256 or not check_password_hash(user.password_hash, password):
            return jsonify(error="Invalid credentials"), 401
        session.clear()
        login_user(user)
        return jsonify(ok=True, csrf=generate_csrf())

    @app.post("/api/logout")
    @login_required
    def sign_out():
        logout_user()
        session.clear()
        return jsonify(ok=True)

    @app.get("/api/profile")
    @login_required
    def profile():
        return jsonify(username=current_user.username, skills=current_user.skills)

    @app.put("/api/profile")
    @login_required
    def update_profile():
        data = request.get_json(silent=True)
        skills = data.get("skills") if isinstance(data, dict) else None
        if not isinstance(skills, list) or len(skills)>200 or any(not isinstance(s,str) or not 1<=len(s.strip())<=100 for s in skills):
            return jsonify(error="Invalid skills"), 400
        current_user.skills = list(dict.fromkeys(s.strip() for s in skills))
        db.session.commit()
        return jsonify(skills=current_user.skills)

    @app.post("/api/cv")
    @login_required
    @limiter.limit("3 per minute")
    def analyze_cv():
        from cv_parser import extract_text, extract_skills, MAX_BYTES
        upload = request.files.get("cv")
        if not upload:
            return jsonify(error="Select a CV file"), 400
        try:
            text = extract_text(upload.filename or "", upload.stream.read(MAX_BYTES + 1))
        except Exception:
            return jsonify(error="Unable to read CV. Use a readable PDF or DOCX up to 5 MB."), 400
        try:
            skills = extract_skills(text)
        except Exception:
            return jsonify(error="AI model unavailable or returned invalid data"), 503
        return jsonify(skills=skills)

    @app.get("/")
    def index():
        return send_from_directory(site, "index.html")

    @app.get("/<path:name>")
    def assets(name):
        return send_from_directory(site, name)

    return app
