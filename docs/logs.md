# Project status and logs

## Current status

| Work | Status |
| --- | --- |
| Project folders | Created and verified. |
| Source documents and Markdown guides | Organized under the project root and `docs/`. |
| Django and Django REST Framework | Local environment ready. Health endpoint verified. |
| Login and staff accounts | Local superuser verified. Login, logout, separate sessions, and role lookup tested on SQLite. |
| PostgreSQL integration | Pending coordination with the database team. |
| OPD and appointments | First MVP module. Feature implementation pending. |
| React frontend | Planned after the initial backend work. |

## Work log

### 2026-12-01

- Confirmed the existing `.venv` uses Python 3.14.0 with Django 5.2.19 and DRF 3.18.3.
- Ran `backend/manage.py migrate`; reported no migrations to apply.
- Started the dev server on `127.0.0.1:8000` and verified `/api/health/` returned `200 {"status":"ok"}` and `/admin/` redirected with `302` to the login page.

### 2026-11-27

- Reviewed the project roadmap and technology stack guide and captured the MVP and the four-intern team split.
- Created the top-level project folders and the six backend module folders. Verified the directory structure.
- Moved both Word documents into `docs/` and added the README, agent guide, project context, decision log, and this status log. Verified that both Word files match their original checksums and all Markdown links resolve.
- Recorded the team's decision to finish the first MVP module before moving to the next.
- Created a Python 3.14 virtual environment, installed Django 5.2 LTS and Django REST Framework, and initialized the Django project in `backend/`.
- Added the accounts app, a custom user model, Django Admin registration, and session APIs. Applied the initial migrations to local SQLite and verified the health and admin login routes.
- Ran two account tests covering CSRF checks, invalid credentials, separate sessions, role lookup, and logout. Django reported no pending model changes.
- Verified that Django Admin can create a user and a role group. Rolled back the temporary test records.
- Verified the active local superuser. Started Django on port 8001 and confirmed that the health API and admin login page both responded successfully.
- Added a Django request flow diagram for the login API. Checked its route, function, and model labels against the backend code.
- Paused after reviewing [the Django login flow](django-request-flow.png). The local backend and superuser are ready. At the next session, choose the next step together. Creating the first regular staff account and starting patient registration are both open.

For each completed step, add a dated entry with the change and the check performed. Update the current status table when a milestone changes.
