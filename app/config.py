import os

from dotenv import load_dotenv

load_dotenv()

class Config:
    JWT_SECRET = os.environ.get("JWT_SECRET")
    JWT_ALGORITHM = "HS256"
    TOKEN_TTL_MINUTES = 60
    DEBUG = os.environ.get("FLASK_DEBUG") == "1"

class DevelopmentConfig(Config):
    DEBUG = True
    DATABASE = os.environ.get("DEV_DATABASE_PATH", "instance/recipes-dev.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(DATABASE)}"
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60  # seconds

class TestingConfig(Config):
    TESTING = True
    DATABASE = os.environ.get("TESTING_DATABASE_PATH", "instance/recipes-test.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(DATABASE)}"
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 60  # seconds

class ProductionConfig(Config):
    DEBUG = False
    DATABASE = os.environ.get("PROD_DATABASE_PATH", "instance/recipes.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.abspath(DATABASE)}"

config_name = os.environ.get("CONFIG_NAME", "development")

config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
