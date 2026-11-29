# Refactor Plan

## Acceptance list (public contract)

- `POST /register` → 201 when user created, 400 on duplicate username
- `POST /login` → 200 with JWT on valid creds, 401 on bad creds
- `GET /recipes` → 200 when user is authenticated with valid `Authorization: Bearer <token>`, 401 when header is missing/invalid
- `POST /recipes` → 201 when recipe is created successfully, 401 when user is not authenticated
- `GET /recipes/{id}` → 200 when recipe is found and user is authenticated, 401 when user is not authenticated, 404 when recipe is not found
- `PATCH /recipes/{id}` → 200 when recipe is updated successfully, 401 when user is not authenticated, 404 when recipe is not found
- `DELETE /recipes/{id}` → 204 when recipe is deleted successfully, 401 when user is not authenticated, 404 when recipe is not found
- `GET /users` → 200 with list of users when authenticated as admin, 403 when authenticated as non-admin, 401 when not authenticated

## Target package layout

- app/
  - **init**.py
  - auth/
    - **init**.py
    - routes.py # HTTP endpoints for auth (register, login)
    - services.py # auth and JWT logic
    - data.py # user queries / DB access
  - recipes/
    - **init**.py
    - routes.py # HTTP endpoints for recipes
    - services.py # recipe and permission logic
    - data.py # recipe queries / DB access
  - users/
    - **init**.py
    - routes.py # HTTP endpoints for user/admin views
    - services.py # admin/role logic
    - data.py # user-related queries (if separated later)
  - config.py # configuration values (dev/test/prod later)
  - extensions.py # shared things like DB, JWT instances later

  ## Counts

- Distinct responsibilities in `app.py`: 5
- Acceptance list items: 8
