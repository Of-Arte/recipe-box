import jwt

from datetime import datetime, timedelta, timezone
from flask import current_app
from ..auth_helpers import get_db
from werkzeug.security import check_password_hash

def issue_token(user):
    config = current_app.config
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user["id"]),
        "username": user["username"],
        "role": user["role"],
        "iat": now,
        "exp": now + timedelta(minutes=config["TOKEN_TTL_MINUTES"]),
    }
    return jwt.encode(claims, config["JWT_SECRET"], algorithm=config["JWT_ALGORITHM"])

def authenticate_user(username, password):
        if not username or not password:
            return None
        
        row = get_db().execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
        
        if row is None or not check_password_hash(row["password_hash"], password):
            return None

        return row
