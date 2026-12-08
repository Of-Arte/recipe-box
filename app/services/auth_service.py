import jwt

from datetime import datetime, timedelta, timezone
from flask import current_app
from werkzeug.security import check_password_hash
from ..models import Recipe, User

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
        
        user = User.query.filter_by(username=username).first()
        
        if user is None or not check_password_hash(user.password, password):
            return None

        return user
