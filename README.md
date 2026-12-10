# Student and Course Management API

A Flask REST API backed by PostgreSQL for managing courses, students, and student accounts.

## Requirements

- Python 3.12 or later
- PostgreSQL
- Postman (for the API collection)

## Setup

Create and activate a virtual environment, then install the dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a PostgreSQL database and the application login if they do not already exist. Connect to PostgreSQL as an administrator:

```powershell
psql -U postgres -d postgres
```

Then run:

```sql
CREATE DATABASE student_management;
CREATE ROLE student_app LOGIN;
\password student_app
GRANT CONNECT ON DATABASE student_management TO student_app;
\q
```

The `\password` command prompts for the database password without putting it in the command history. If the database or role already exists, do not create it again.

From the project directory, apply the schema and sample data once:

```powershell
psql -U postgres -d student_management -f sql/schema.sql
psql -U postgres -d student_management -f sql/seed.sql
```

The schema creates `courses`, `students`, and `users`, including primary keys, unique constraints, a student-to-course foreign key, an index on `students.course_id`, and role checks. It grants `student_app` SELECT/INSERT/UPDATE/DELETE on courses and students, SELECT/INSERT on users, and USAGE/SELECT on the course and student ID sequences. Run the scripts as the table owner or a PostgreSQL administrator.

Copy `.env.example` to `.env` if `.env` does not already exist. Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` to match the database and role you created. Use the password entered with `\password student_app` for `DB_PASSWORD`. Keep `.env` private; it is ignored by Git.

If an administrator account does not already exist, create one by running the account setup tool and choosing `admin`:

```powershell
python auth.py
```

Enter and confirm a password of 12-128 characters when prompted. The tool stores a password hash, not the password. To manually create a login for an existing student, run `python auth.py`, choose `student`, and enter that student's ID. Normally, student login accounts are created automatically in the same transaction as student registration.

## Run the API

From the project directory with the virtual environment active:

```powershell
flask --app app run --port 5000
```

The API is available at `http://127.0.0.1:5000`. The root route (`GET /`) is a simple application status response. All `/api` endpoints require HTTP Basic Authentication.

## API endpoints

| Method | Path | Access |
|---|---|---|
| `GET` | `/api/courses` | Admin |
| `GET` | `/api/courses/<course_id>` | Admin; students can view their assigned course |
| `POST` | `/api/courses` | Admin |
| `GET` | `/api/courses/<course_id>/students` | Admin |
| `POST` | `/api/students` | Admin |
| `GET` | `/api/students` | Admin |
| `GET` | `/api/students/<student_id>` | Admin or that student |
| `PATCH` | `/api/students/<student_id>` | Admin |
| `DELETE` | `/api/students/<student_id>?mode=restrict` | Admin; rejects enrolled students |
| `DELETE` | `/api/students/<student_id>?mode=delete` | Admin; deletes the student and their login account, not the course |

Student login names are `student_<student_id>`. Passwords are hashed before they are stored. Student accounts can only read their own student details and assigned course.

### Register a student

```json
{
  "first_name": "Test",
  "last_name": "Student",
  "email": "test@example.com",
  "course_id": 1,
  "password": "use-a-private-password"
}
```

Registration validates that the course exists and creates the student and login account in the same transaction. The response does not include the password or its hash.

## Postman

Import [`postman/collection.json`](./postman/collection.json) in the Postman VS Code extension using **Import > File**. Postman does not automatically read the project's `.env` file. In the selected environment, set `admin_password` to the local admin password and `student_password` to a separate test password of 12-128 characters. Set each as a private Current value; leave shared/initial values blank and do not export or share credentials. Environment values override collection variables. The verified run used the environment named `env`.

Run `Student Lifecycle` with the local Flask server and PostgreSQL database available. It registers a temporary student, checks retrieval and course reassignment, validates inputs and permissions, tests restricted deletion, then deletes the student and verifies that the course remains. The separate `Course Management - manual` request creates a persistent course; run it only when that setup is wanted.

## Postman test result

The Postman Collection Runner completed one iteration in environment `env`: **42 tests passed, 0 failed, 0 skipped**. The run took 10.228 seconds, with an average response time of 181 ms. It included a successful manual course-creation request (`201 Created`), which leaves that course in the database. The lifecycle checks also confirmed restricted deletion, successful student/account deletion, the deleted student's `404` response, rejection of the deleted student's credentials with `401`, and that the associated course remained available (`200`).

The Runner reported that the `GET /` response body was not persisted. `DEVELOPMENT.md` also records a separate local HTTP harness result; it is not part of this Postman Runner total.
