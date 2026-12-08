from ..models import Recipe
from ..extensions import db

def recipe_model_to_dict(recipe: Recipe) -> dict:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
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
