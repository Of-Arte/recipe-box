from .extensions import db
from flask import Flask
from .config import config_by_name
from .routes.auth import auth_bp
from .routes.recipes import recipes_bp
from .auth_helpers import load_current_user
from .extensions import db, migrate, cache, limiter 

def create_app(config_name):
    app = Flask(__name__)

    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    if not app.config.get("JWT_SECRET"):
        raise RuntimeError(
            "JWT_SECRET is not set. Copy .env.example to .env and put a long random secret in it."
        )

    app.before_request(load_current_user)

    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp, url_prefix="/recipes")
    return app