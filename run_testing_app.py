from app import create_app
from init_db import init_db

app = create_app("testing")
init_db(app)
app.run(debug=True)

# This file exposes the Flask app for `flask --app run_testing_app run`.
