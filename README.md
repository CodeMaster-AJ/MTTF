# Smart Hospital Operations Automation System

SHOAS helps hospital staff manage OPD appointments, beds and discharge tasks, pharmacy stock alerts, and daily operational reports.

Four interns are working in two pairs, one on the Django REST backend and one on PostgreSQL.

## Run the backend locally

From the project root on macOS or Linux, run these steps with Python 3.14.

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python backend/manage.py migrate
.venv/bin/python backend/manage.py runserver
```

Open `http://127.0.0.1:8000/api/health/` to check that the API is running. The local setup uses SQLite while the database team prepares PostgreSQL.

## Create staff accounts

Run `.venv/bin/python backend/manage.py createsuperuser` once to create a local administrator. Sign in at `http://127.0.0.1:8000/admin/` to add users and assign Django groups. Groups represent project roles. Django's **Staff status** setting grants access to the admin site, where the user's permissions control what they can see and change.

| Route | Purpose |
| --- | --- |
| `GET /api/auth/csrf/` | Get the CSRF token needed for a POST. |
| `POST /api/auth/login/` | Send a JSON object with `username` and `password` to start a session. |
| `GET /api/auth/me/` | Get the signed-in user's ID, username, and roles. |
| `POST /api/auth/logout/` | End the current session. |

Keep cookies between requests and send the token in the `X-CSRFToken` header for POST requests. Get a fresh token after login.

## Project files

- [Project context and source documents](docs/context.md)
- [Django request flow diagram](docs/django-request-flow.png)
- [Current status and dated logs](docs/logs.md)
- [Team decisions and open questions](docs/decisions.md)
- [AI agent instructions](AGENTS.md)
