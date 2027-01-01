# Project status and logs

## Current status

| Work | Status |
| --- | --- |
| Project folders | Created and verified. |
| Source documents and Markdown guides | Organized under the project root and `docs/`. |
| Django and Django REST Framework | Local environment ready. Health endpoint verified. |
| Login and staff accounts | Local superuser verified. Receptionist and Doctor demo logins verified on the live local queue. Login, logout, separate sessions and role lookup tested on SQLite. |
| PostgreSQL integration | Pending coordination with the database team. |
| OPD and appointments | Local walk-in demo working: register, book, queue token, start and complete consultation. Role-specific sidebar, patient directory and completed visits verified. Doctors publish slots; patients and reception book them. In-app reminders, confirmation, cancellation and a 30-day no-show report complete the Module 01 demo on SQLite. |
| Beds and discharge | Ward board supports admission, discharge preparation, discharge and housekeeping turnover. |
| Pharmacy | Batch receipts and issues, expiry and low-stock alerts working locally. |
| Reports | Daily operational metrics, JSON and CSV export working locally. |
| Roles | Local administrator plus reception, doctor, patient, nurse, housekeeper, pharmacist and manager. |
| React frontend | Planned after the initial backend work. |

## Work log

### 2027-01-01

- Published the staged SQLite backend, templates, README and docs to the team GitHub repository on `handoff/sqlite-backend` and `main`.
- Finished Module 01 on SQLite. Applied appointments migration 0003, started the minute-based portal reminder worker, and added patient confirmation/cancellation and staff no-show analytics. All 12 Django tests passed. Verified the patient portal and no-show report via live HTTP login on port 8001.

- Expanded the local MVP to four modules. Added scheduling, patient self-booking, no-show tracking, ward turnover, pharmacy batch management and daily reports, with session-protected JSON endpoints. Added sample records and five local accounts via setup_operations. Applied migrations on SQLite; shared PostgreSQL review remains pending.
- Nine Django tests passed, including duplicate reservation, patient isolation, role restrictions, bed turnover and stock guards. Signed in over HTTP as all seven demo users and verified each workspace returned 200.

- Added separate sign-in and workspace layouts, patient search and booking from the directory, queue totals, and a completed visit list scoped to the signed-in role. Split page routes by module and updated the README file guide.
- Ran all four Django tests and checked both demo accounts against the restarted server on port 8001. Verified standalone login, role-specific navigation and completed visits.

- Implemented the local outpatient presentation workflow in the patients and appointments apps, with role checks, HTML forms and a shared queue. Added one-time local demo setup and a file guide in the README.
- Reviewed and applied the Patient and Visit migrations on SQLite. Shared PostgreSQL schema review is pending with the database team.
- Ran all three Django tests. Verified each demo account could sign in over HTTP and see its expected actions and the synthetic visit on port 8001.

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
