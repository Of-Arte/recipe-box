from app import create_app
from init_db import init_db

app = create_app("testing")
init_db(app)

with app.test_client() as client:
    response = client.post("/register", json={
        "username": "test-user-manual", 
        "password": "test-pass-123"
    }) # sends JSON to route, expecting JSON back

    print(response.status_code)
    print(response.get_json() or response.data)