from ..models import Recipe, Tag
from ..extensions import db

def recipe_model_to_dict(recipe: Recipe) -> dict:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "tags": [tag_model_to_dict(t) for t in recipe.tags],
        "is_public": bool(recipe.is_public),
        "user_id": recipe.user_id,
    }

def list_recipes_for_user(user):
    query = Recipe.query

    if user is None:
        recipes = query.filter(Recipe.is_public == 1).order_by(Recipe.id).all()
        return [recipe_model_to_dict(r) for r in recipes]

    elif user["role"] == "admin":
        recipes = query.order_by(Recipe.id).all()
        return [recipe_model_to_dict(r) for r in recipes]

    else:
        recipes = query.filter(
            (Recipe.is_public == 1) | (Recipe.user_id == user["id"])
        ).order_by(Recipe.id).all()
        return [recipe_model_to_dict(r) for r in recipes]

def list_public_recipes():
    query = Recipe.query

    recipes = Recipe.query.filter(Recipe.is_public == 1).order_by(Recipe.id).all()
    return [recipe_model_to_dict(r) for r in recipes]

def get_recipe_for_user(recipe_id, user):
    recipe = Recipe.query.get(recipe_id)

    if recipe is None:
        return ({"error": "recipe not found"}, 404)

    if not recipe.is_public:
        if user is None:
            return ({"error": "authentication required"}, 401)
        if not (user["role"] == "admin" or recipe.user_id == user["id"]):
            return ({"error": "this recipe is private"}, 403)

    return (recipe_model_to_dict(recipe), 200)

def tag_model_to_dict(tag: Tag) -> dict:
    return {
        "id": tag.id,
        "name": tag.name,
    }

def resolve_tags(tag_names):
    if not isinstance(tag_names, list) or not all(isinstance(n, str) for n in tag_names):
        raise ValueError("tags must be a list of strings")

    names = {n.strip() for n in tag_names if n.strip()}
    if not names:
        return []

    existing = Tag.query.filter(Tag.name.in_(names)).all()
    existing_names = {t.name for t in existing}

    new_tags = [Tag(name=name) for name in names - existing_names]
    db.session.add_all(new_tags)

    return existing + new_tags


def get_all_tags():
    tags = Tag.query.order_by(Tag.id).all()

    return ([tag_model_to_dict(t) for t in tags], 200)


def get_recipe_tags(recipe_id):
    recipe = Recipe.query.get(recipe_id)

    if recipe is None:
        return ({"error": "recipe not found"}, 404)

    tags = sorted(recipe.tags, key=lambda t: t.id)
    return ([tag_model_to_dict(t) for t in tags], 200)
