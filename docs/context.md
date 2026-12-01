# Project context

SHOAS is an internship project for hospital operations. The initial MVP covers four workflows.

| Workflow | MVP scope |
| --- | --- |
| OPD and appointments | Patient registration, doctor schedules, booking, queue tokens, and appointment status. |
| Beds and discharge | Ward-wise availability, occupancy, discharge tasks, and cleaning status. |
| Pharmacy inventory | Medicine stock, expiry tracking, and low-stock alerts. |
| Dashboard and reports | Appointment volume, waiting time, bed utilization, stock alerts, and daily operational reports. |

## Team and technical plan

The current team has four interns. Two handle PostgreSQL setup and database design. Two handle the Django and Django REST Framework setup and backend APIs. The teams coordinate on models, schema, and migrations.

The technical plan proposes React and TypeScript for the frontend, Django REST Framework for the API, and PostgreSQL for operational data. The backend follows a modular monolith with apps for accounts, patients, appointments, beds, pharmacy, and analytics. The guide proposes Celery and Redis for background jobs, with n8n and forecasting added when a workflow calls for them.

The team is setting up authentication before implementing the OPD workflow. The `accounts` app uses Django sessions for login and Django groups for roles. Staff accounts are provisioned through Django Admin. React comes after the initial backend work.

## Source documents

- [Project roadmap](Smart_Hospital_Operations_Automation_Roadmap.docx)
- [Technology stack guide](Alinexora_SHOAS_Technology_Stack.docx)
