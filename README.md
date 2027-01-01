# Smart Hospital Operations Automation System

SHOAS helps hospital staff manage OPD appointments, beds and discharge tasks, pharmacy stock alerts, and daily operational reports.

Four interns are working in two pairs, one on the Django REST backend and one on PostgreSQL.

## Demo accounts and modules

Sign in at [the local hospital desk](http://127.0.0.1:8001/). The same login page selects a workspace from the account's roles. Passwords are generated locally.

| Account | Demo workflow | Password location |
|---|---|---|
| `demo.reception` | Register patients, reserve doctor slots, track the queue and mark missed appointments. | `.env.demo` |
| `demo.doctor` | Publish half-hour appointment slots and start or complete assigned visits. | `.env.demo` |
| `demo.patient` | Book an available slot and see personal appointments and tokens. | `.env.operations` |
| `demo.nurse` | Add ward beds, admit a registered patient and confirm discharge. | `.env.operations` |
| `demo.housekeeper` | See bed status and mark a discharged bed clean and available. | `.env.operations` |
| `demo.pharmacist` | Receive batches, issue units and check expiry and low-stock alerts. | `.env.operations` |
| `demo.manager` | View today's activity and current occupancy and stock indicators. Export CSV. | `.env.operations` |
| Existing local superuser | Access operational screens and manage users, groups and patient-account links in Django Admin. | Existing administrator credentials |

A patient account needs the **Patient** group and a link to its patient record under Django Admin → Patients. Walk-in patients can register at reception without an account. The demo uses UTC throughout.

## Module 01 — Smart OPD and appointment management

Patients book through **My appointments**. The visit ID is the token. For a scheduled visit within the next 24 hours, the patient sees an in-app reminder and can confirm or cancel. Cancelling preserves the original time on the visit and releases the slot. Reception sees confirmations in **Doctor schedules**.

Start the reminder worker alongside Django with `.venv/bin/python backend/manage.py appointment_reminders --watch`. It checks once a minute. The portal also checks on page load so newly due reminders appear immediately. Reminders are delivered inside the portal.

Reception marks missed visits under **Doctor schedules**. **No-show analytics** shows the last 30 UTC calendar days through the present. Its rate is missed / (attended + missed), with pending outcomes reported separately. Doctors see their own appointments. Reception and managers see the department total.

## Present the outpatient workflow

1. Open [the local outpatient desk](http://127.0.0.1:8001/) and sign in as `demo.reception`. Both local passwords are in `.env.demo` in the project root.
2. Choose **Register a patient** in the sidebar and enter a fictional name. The booking page selects that patient for you. Pick `demo.doctor` and add the visit to the queue. The token is the visit's unique number.
3. Sign out and sign in as `demo.doctor`. Start the consultation, then complete the visit. Refresh the page to see the saved status. Reception can also see the updated queue.

Use **Patient directory** to search by name and book a return visit. **Completed visits** lists finished consultations across dates, limited to the signed-in user's scope.

The queue shows today's walk-ins and today's scheduled appointments. Reception sees all today's visits. Each doctor sees their own. A superuser can demonstrate both actions. One synthetic visit for Robin Example is included when you first set up the demo.

## How the code fits together

| File in `backend/` | What to look for |
|---|---|
| `appointments/schedule.py` | Publishes half-hour slots, handles reservations and marks missed appointments. |
| `patients/portal.py`, `patients/admin.py` | Serve the patient's personal booking page and let the administrator link a login to a record. |
| `beds/models.py`, `views.py`, `urls.py` | Define the bed states, allowed transitions and ward pages. |
| `pharmacy/models.py`, `views.py`, `urls.py` | Store batches and validate receipts and stock issues. |
| `analytics/views.py`, `tests.py` | Calculate daily metrics, export CSV and test cross-module workflows. |
| `api.py` in patients, appointments, beds and pharmacy | Provide JSON access using the same session and role rules as the workspaces. |
| `accounts/management/commands/setup_operations.py` | Adds the five other demo accounts and sample records. |
| `manage.py` | Runs project commands such as starting the server and creating database tables. |
| `config/settings.py` | Lists active modules, templates and the local database. |
| `config/urls.py` | Connects a browser address to a Python function or Django's built-in login and logout pages. |
| `accounts/models.py`, `admin.py` | Define the staff user and make it available in Django Admin. |
| `accounts/roles.py` | Checks whether an account may perform a reception or doctor action. |
| `accounts/urls.py`, `views.py` | Provide session login, logout and user details for API clients. |
| `accounts/management/commands/setup_demo.py` | Creates the two local logins and one example visit. |
| `patients/models.py`, `views.py` | Store a patient's ID and name, validate the registration form and open booking. |
| `appointments/models.py` | Stores a visit with its patient, doctor, booking time and status. |
| `appointments/views.py` | Validates the booking, selects visible visits and updates consultation status. |
| `accounts/context_processors.py` | Gives every workspace page the signed-in user's roles for its sidebar. |
| `patients/urls.py`, `appointments/urls.py` | List the page addresses belonging to each module. |
| `templates/base.html` | Shared HTML document and CSS. |
| `templates/login.html`, `workspace.html` | Standalone sign-in form and the signed-in layout with sidebar. |
| `templates/form.html`, `directory.html`, `queue.html` | Registration and booking forms, patient search, and visit tables. |
| `accounts/tests.py`, `appointments/tests.py` | Check authentication, access rules and the outpatient workflow. |
| `migrations/0001_initial.py` in each installed project app | Django-generated instructions that create the module's tables. |
| `__init__.py`, `config/asgi.py`, `config/wsgi.py` | Python package markers and Django's server entry points. |

## Run the backend locally

From the project root on macOS or Linux, run these steps with Python 3.14.

```sh
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python backend/manage.py migrate
.venv/bin/python backend/manage.py setup_demo  # once per fresh local database
.venv/bin/python backend/manage.py setup_operations  # once after setup_demo
.venv/bin/python backend/manage.py runserver 127.0.0.1:8001
```

Open `http://127.0.0.1:8001/api/health/` to check that the API is running. The local setup uses SQLite while the database team prepares PostgreSQL.

## Create staff accounts

Run `.venv/bin/python backend/manage.py createsuperuser` once to create a local administrator. Sign in at `http://127.0.0.1:8001/admin/` to add users and assign Django groups. Groups represent project roles. Django's **Staff status** setting grants access to the admin site, where the user's permissions control what they can see and change.

| Route | Purpose |
| --- | --- |
| `GET /api/auth/csrf/` | Get the CSRF token needed for a POST. |
| `POST /api/auth/login/` | Send a JSON object with `username` and `password` to start a session. |
| `GET /api/auth/me/` | Get the signed-in user's ID, username, and roles. |
| `POST /api/auth/logout/` | End the current session. |

| Module API | Methods and scope |
|---|---|
| `/api/patients/` | Reception GET / POST (`full_name`) |
| `/api/visits/` | Today's visits for reception or the assigned doctor. Reception may POST a walk-in with `patient` and `doctor` IDs. |
| `/api/beds/` | Nurse or housekeeping GET. Patient IDs are visible only to nurses and administrators. |
| `/api/batches/` | Pharmacy GET / POST (`medicine`, `lot`, `expiry` as YYYY-MM-DD, `quantity`, `low_stock_level`) |
| `/api/reports/daily/` | Manager GET, matching the report and CSV. |

Run the automated suite from the project root with `(cd backend && ../.venv/bin/python manage.py test)`. The tests use a separate temporary database.

Keep cookies between requests and send the token in the `X-CSRFToken` header for POST requests. Get a fresh token after login.

## Project files

- [Project context and source documents](docs/context.md)
- [Django request flow diagram](docs/django-request-flow.png)
- [Current status and dated logs](docs/logs.md)
- [Team decisions and open questions](docs/decisions.md)
- [AI agent instructions](AGENTS.md)
