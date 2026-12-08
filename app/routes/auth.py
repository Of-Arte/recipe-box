import sqlite3

from flask import Blueprint, g, jsonify, request
from werkzeug.security import generate_password_hash
from ..auth_helpers import admin_required, login_required, get_db
from ..services.auth_service import issue_token, authenticate_user


auth_bp = Blueprint("auth", __name__)


def user_to_dict(row):
    return {"id": row["id"], "username": row["username"], "role": row["role"]}


@auth_bp.get("/")
def hello():
    return jsonify(
        {
            "message": "Recipe Box API (secured)",
            "recipes": "/recipes",
            "register": "POST /register",
            "login": "POST /login",
        }
    )


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400
    if len(password) < 8:
        return jsonify({"error": "password must be at least 8 characters"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'user')",
            (username, generate_password_hash(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "that username is taken"}), 409
    row = db.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    return jsonify(user_to_dict(row)), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400
    user = authenticate_user(username, password)
    if user is None:
        return jsonify({"error": "invalid username or password"}), 401
    
    token = issue_token(user)
    return jsonify(
        {
            "token": token,
            "token_type": "Bearer",
            "expires_in": 60 * 60,
            "user": user_to_dict(user),
        }
    )


@auth_bp.get("/me")
@login_required
def me():
    return jsonify(g.current_user)


@auth_bp.get("/users")
@admin_required
def list_users():
    users = User.query.order_by(User.id).all()
    body = [
        {
            "id": user.id,
            "username": user.username,
            "role": user.role,
        }
        for user in users
    ]
    return jsonify(body)