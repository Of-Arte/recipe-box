import random
from app import create_app

# runs with python3 -m tests.test_client

TAG_POOL = ["breakfast", "quick", "vegan", "dessert", "spicy", "gluten-free", "party", "healthy"]

app = create_app("testing")

def log_response(label, response):
    """Print the endpoint label, status code, and parsed response body."""
    print(f"=== {label} ===")
    print("Status:", response.status_code)
    print("Body:", response.get_json(silent=True) or response.data.decode("utf-8", errors="replace"))
    print()

with app.test_client() as client:
    # 1. POST /register
    register_res = client.post(
        "/register",
        json={"username": "test-user-manual", "password": "test-pass-123"},
    )
    log_response("POST /register", register_res)

    # 2. POST /login
    login_res = client.post(
        "/login",
        json={"username": "test-user-manual", "password": "test-pass-123"},
    )
    log_response("POST /login", login_res)
    token = (login_res.get_json(silent=True) or {}).get("token", "")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 3. GET /recipes
    list_res = client.get("/recipes", headers=auth_headers)
    log_response("GET /recipes", list_res)

    # 4. POST /recipes
    random_tags = random.sample(TAG_POOL, k=random.randint(1, 3))
    create_res = client.post(
        "/recipes",
        headers=auth_headers,
        json={
            "title": "Manual Test Pancakes",
            "ingredients": "flour, milk, eggs",
            "instructions": "Mix and cook on a griddle",
            "is_public": True,
            "tags": random_tags,
        },
    )
    log_response("POST /recipes", create_res)
    recipe_id = (create_res.get_json(silent=True) or {}).get("id", 1)

    # 5. GET /recipes/{id}
    get_res = client.get(f"/recipes/{recipe_id}", headers=auth_headers)
    log_response(f"GET /recipes/{recipe_id}", get_res)

    # 6. PATCH /recipes/{id}
    patch_res = client.patch(
        f"/recipes/{recipe_id}",
        headers=auth_headers,
        json={"title": "Manual Test Pancakes (Updated)"},
    )
    log_response(f"PATCH /recipes/{recipe_id}", patch_res)

    # 7. DELETE /recipes/{id}
    delete_res = client.delete(f"/recipes/{recipe_id}", headers=auth_headers)
    log_response(f"DELETE /recipes/{recipe_id}", delete_res)

    # 8. GET /users
    users_res = client.get("/users", headers=auth_headers)
    log_response("GET /users", users_res)
