import sqlite3
import jwt
from functools import wraps
from flask import current_app, g, jsonify, request

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db

def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def load_current_user():
    g.current_user = None
    header = request.headers.get("Authorization", "")
    if not header:
        return None
    if not header.startswith("Bearer "):
        return jsonify({"error": "authorization header must be 'Bearer <token>'"}), 401
    token = header[len("Bearer "):]
    config = current_app.config
    try:
        claims = jwt.decode(token, config["JWT_SECRET"], algorithms=[config["JWT_ALGORITHM"]])
    except jwt.ExpiredSignatureError:
        return jsonify({"error": "token expired, please log in again"}), 401
    except jwt.InvalidTokenError:
        return jsonify({"error": "invalid token"}), 401
    g.current_user = {
        "id": int(claims["sub"]),
        "username": claims["username"],
        "role": claims["role"],
    }
    return None

def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if g.current_user is None:
            return jsonify({"error": "authentication required"}), 401
        return view(*args, **kwargs)

    return wrapper

def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if g.current_user["role"] != "admin":
            return jsonify({"error": "admin role required"}), 403
        return view(*args, **kwargs)

    return wrapper

def is_owner_or_admin(recipe, user):
    if user is None:
        return False
    owner_id = recipe if isinstance(recipe, int) else (
        recipe.user_id if hasattr(recipe, "user_id") else recipe["user_id"]
    )
    return user["id"] == owner_id or user["role"] == "admin"
