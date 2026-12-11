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

