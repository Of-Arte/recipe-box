from flask import Blueprint, g, jsonify, request, url_for
from sqlalchemy.exc import IntegrityError
from ..extensions import db, cache
from ..models import Recipe
from ..auth_helpers import is_owner_or_admin, login_required
from ..services.recipe_service import (
    list_recipes_for_user,
    list_public_recipes,
    get_recipe_for_user,
    recipe_model_to_dict,
    get_all_tags,
    get_recipe_tags,
    resolve_tags,
)

recipes_bp = Blueprint("recipes", __name__)

@cache.cached(timeout=60)
@recipes_bp.get("")
def list_recipes():
    user = g.current_user
    recipes = list_recipes_for_user(user)
    return jsonify(recipes)

@cache.cached(timeout=60)
@recipes_bp.get("/public")
def get_public_recipes():
    recipes = list_public_recipes()
    return jsonify(recipes)

@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    user = g.current_user
    body, status = get_recipe_for_user(recipe_id, user)
    return jsonify(body), status

@recipes_bp.get("/tags")
@login_required
def list_tags():
    user = g.current_user
    body, status = get_all_tags()
    return jsonify(body), status

@recipes_bp.get("/tags/<int:recipe_id>")
@login_required
def get_tag(recipe_id):
    user = g.current_user
    body, status = get_recipe_tags(recipe_id)
    return jsonify(body), status

@recipes_bp.post("")
@login_required
def create_recipe():
    data = request.get_json(silent=True)

    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400

    try:
        tags = resolve_tags(data.get("tags", []))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        tags=tags,
        is_public=int(bool(data.get("is_public", True))),
        user_id=g.current_user["id"],
    )

    db.session.add(recipe)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409

    cache.delete_cached(list_recipes, path=url_for("recipes.list_recipes"))

    return jsonify(recipe_model_to_dict(recipe)), 201

@recipes_bp.patch("/<int:recipe_id>")
@login_required
def update_recipe(recipe_id):
    recipe = Recipe.query.get(recipe_id)

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if not is_owner_or_admin(recipe, g.current_user):
        return jsonify({"error": "you can only edit your own recipes"}), 403

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    if not any(field in data for field in ("title", "ingredients", "instructions", "is_public", "tags")):
        return jsonify({"error": "nothing to update"}), 400

    for column in ("title", "ingredients", "instructions"):
        if column in data:
            setattr(recipe, column, data[column])

    if "is_public" in data:
        recipe.is_public = int(bool(data["is_public"]))

    if "tags" in data:
        try:
            recipe.tags = resolve_tags(data["tags"])
        except ValueError as e:
            return jsonify({"error": str(e)}), 400

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "a recipe with that title already exists"}), 409

    return jsonify(recipe_model_to_dict(recipe))

@recipes_bp.delete("/<int:recipe_id>")
@login_required
def delete_recipe(recipe_id):
    recipe = Recipe.query.get(recipe_id)

    if recipe is None:
        return jsonify({"error": "recipe not found"}), 404

    if not is_owner_or_admin(recipe, g.current_user):
        return jsonify({"error": "you can only delete your own recipes"}), 403
        
    db.session.delete(recipe)
    db.session.commit()

    return "", 204