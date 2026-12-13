"""Create and seed recipes.db. Run once after cloning: python init_db.py

Seeds three demo accounts (see README) and three recipes, one of them private.
Passwords are stored ONLY as werkzeug hashes.
"""

from flask_migrate import upgrade
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import Recipe, User


def init_db(app):
    """Create tables if they don't exist and seed demo data if empty."""

    USERS = [
        ("admin", "admin-pass-123", "admin"),
        ("alice", "alice-pass-123", "user"),
        ("bob", "bob-pass-123", "user"),
    ]

    RECIPES = [
        # (title, ingredients, instructions, is_public, owner username)
        (
            "Shakshuka",
            "eggs, tomatoes, peppers, onion, cumin, paprika",
            "Simmer the sauce, crack in the eggs, cover until just set.",
            1,
            "alice",
        ),
        (
            "Overnight oats",
            "rolled oats, milk, yogurt, chia seeds, honey",
            "Stir everything together and refrigerate overnight.",
            1,
            "bob",
        ),
        (
            "Secret family hot sauce",
            "habaneros, garlic, vinegar, a secret ingredient",
            "If we wrote it down here, it wouldn't be a secret.",
            0,
            "alice",
        ),
    ]

    with app.app_context():
        upgrade()

        existing_users = User.query.count()
        if existing_users == 0:
            users_by_name = {
                u: User(
                    username=u,
                    password_hash=generate_password_hash(p),
                    role=r,
                )
                for (u, p, r) in USERS
            }
            db.session.add_all(users_by_name.values())
            db.session.flush()

            recipes = [
                Recipe(
                    title=t,
                    ingredients=i,
                    instructions=s,
                    is_public=p,
                    user_id=users_by_name[owner].id,
                )
                for (t, i, s, p, owner) in RECIPES
            ]
            db.session.add_all(recipes)
            db.session.commit()
            print(f"Created DB: {len(USERS)} users and {len(RECIPES)} recipes.")
            print("Demo logins: " + ", ".join(f"{u} / {p}" for (u, p, _) in USERS))
        else:
            print(f"Current DB already has {existing_users} users - nothing to do.")


if __name__ == "__main__":
    from app import create_app
    from app.config import config_name

    init_db(create_app(config_name))
