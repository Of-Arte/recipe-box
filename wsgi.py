from app import create_app
from app.config import config_name
app = create_app(config_name)
# This file exposes the Flask app for `flask --app wsgi run`.