# Caching Notes

## Never cache

- `/me` – identity and role must always be current
- `/register` – side effects + uniqueness, must always run
- `/users` – can list any user by username; admin-only  
