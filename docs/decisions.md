# Team decisions

## 2026-11-27

- Four interns are split into two pairs. One handles database setup and the other handles backend setup.
- The existing `MTTF` folder is the SHOAS repository root. The project layout follows the folders proposed in the [technology stack guide](Alinexora_SHOAS_Technology_Stack.docx).
- The team is starting with the shared folder layout and setting up the backend one step at a time.
- Complete the first MVP module before starting the next. The roadmap lists OPD and appointments first.
- Build the backend login and staff account foundation first. Defer the React frontend until after the initial backend work.
- Use an extendable Django user model, session authentication, and Django groups as the local starting point. Review the user table and initial migration with the database team before applying them to shared PostgreSQL.

## 2027-01-01 — Local presentation scope

- Demonstrate same-day walk-ins first. Reception registers patients and books them with a doctor. Doctors update their own visits. The visit ID serves as a unique token. These are local demo rules pending team review for shared deployment.

- Share one staff sign-in page. After login, use Django groups to choose navigation and enforce access to reception and consultation features.

- Use one login for seven demo roles and the existing administrator. Patient accounts are linked explicitly to a patient record. Housekeeping sees bed state without patient identity; managers see aggregate metrics.
- Demo appointment slots are 30 minutes in UTC. Reports use the visit date for appointment volume and current state for inventory and bed indicators. Walk-in waiting time uses recorded consultation starts.

- Module 01 uses in-app reminders within 24 hours of a scheduled visit. The no-show rate uses recorded attendance outcomes for scheduled visits in the last 30 UTC calendar days. Cancellation releases the slot and preserves the original appointment time.
- The team shares the Git repository at https://github.com/CodeMaster-AJ/MTTF; the local SQLite handoff is published on `handoff/sqlite-backend`.

## Open questions

- How will the database and backend teams share responsibility for the PostgreSQL schema and Django migrations?
- What staff roles and permissions does the first MVP workflow need?
