from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash
from ..auth_helpers import admin_required, login_required
from ..extensions import db, limiter
from ..models import User
from ..services.auth_service import issue_token, authenticate_user


auth_bp = Blueprint("auth", __name__)


def user_to_dict(user):
    return {"id": user.id, "username": user.username, "role": user.role}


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
@limiter.limit("5 per minute")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400
    if len(password) < 8:
        return jsonify({"error": "password must be at least 8 characters"}), 400
    user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role="user",
    )
    try:
        db.session.add(user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "that username is taken"}), 409
    return jsonify(user_to_dict(user)), 201


@auth_bp.post("/login")
@limiter.limit("5 per minute")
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