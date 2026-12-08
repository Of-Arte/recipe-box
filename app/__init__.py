from app.extensions import db
from .models import User, Recipe
from flask import Flask
from .config import config_by_name
from .auth_helpers import load_current_user, close_db

def create_app(config_name="development"):
    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])
    db.init_app(app)
    if not app.config.get("JWT_SECRET"):
        raise RuntimeError(
            "JWT_SECRET is not set. Copy .env.example to .env and put a long random secret in it."
        )

    app.teardown_appcontext(close_db)
    app.before_request(load_current_user)

    from .routes.auth import auth_bp
    from .routes.recipes import recipes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    return app