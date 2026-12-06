from ..auth_helpers import get_db

def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "user_id": row["user_id"],
    }

def list_recipes_for_user(user):
    db = get_db()
    if user is None:
        rows = db.execute(
            "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
        ).fetchall()
    elif user["role"] == "admin":
        rows = db.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    else:
        rows = db.execute(
            "SELECT * FROM recipes WHERE is_public = 1 OR user_id = ? ORDER BY id",
            (user["id"],),
        ).fetchall()
    return [recipe_to_dict(row) for row in rows]

def list_public_recipes():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM recipes WHERE is_public = 1 ORDER BY id"
    ).fetchall()
    return [recipe_to_dict(row) for row in rows]

def get_recipe_for_user(recipe_id, user):
    db = get_db()
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return ({"error": "recipe not found"}, 404)
    if not row["is_public"]:
        if user is None:
            return ({"error": "authentication required"}, 401)
        if not (user["role"] == "admin" or row["user_id"] == user["id"]):
            return ({"error": "this recipe is private"}, 403)
    return (recipe_to_dict(row), 200)
