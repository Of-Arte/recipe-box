from sqlalchemy.orm import Mapped, mapped_column
from .extensions import db

class User(db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    role: Mapped[str] = mapped_column(nullable=False, default="user")
    recipes = db.relationship("Recipe", back_populates="user")

class Recipe(db.Model):
    __tablename__ = "recipes"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(nullable=False, unique=True)
    ingredients: Mapped[str] = mapped_column(nullable=False)
    instructions: Mapped[str] = mapped_column(nullable=False, default="")
    cook_time_minutes: Mapped[int] = mapped_column(nullable=True)
    is_public: Mapped[int] = mapped_column(nullable=False, default=1)
    user_id: Mapped[int] = mapped_column(db.ForeignKey("users.id"), nullable=False)
    user = db.relationship("User", back_populates="recipes")
    tags = db.relationship("Tag", secondary="recipe_tags", back_populates="recipes")


class Tag(db.Model):
    __tablename__ = "tags"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(nullable=False, unique=True)
    recipes = db.relationship("Recipe", secondary="recipe_tags", back_populates="tags")


class RecipeTag(db.Model):
    __tablename__ = "recipe_tags"
    recipe_id: Mapped[int] = mapped_column(db.ForeignKey("recipes.id"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(db.ForeignKey("tags.id"), primary_key=True)
