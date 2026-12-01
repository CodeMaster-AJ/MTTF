# Team decisions

## 2026-11-27

- Four interns are split into two pairs. One handles database setup and the other handles backend setup.
- The existing `MTTF` folder is the SHOAS repository root. The project layout follows the folders proposed in the [technology stack guide](Alinexora_SHOAS_Technology_Stack.docx).
- The team is starting with the shared folder layout and setting up the backend one step at a time.
- Complete the first MVP module before starting the next. The roadmap lists OPD and appointments first.
- Build the backend login and staff account foundation first. Defer the React frontend until after the initial backend work.
- Use an extendable Django user model, session authentication, and Django groups as the local starting point. Review the user table and initial migration with the database team before applying them to shared PostgreSQL.

## Open questions

- Where will the team share the Git repository?
- How will the database and backend teams share responsibility for the PostgreSQL schema and Django migrations?
- What staff roles and permissions does the first MVP workflow need?
