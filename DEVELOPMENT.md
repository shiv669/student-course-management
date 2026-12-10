## Database connection

Installed Psycopg to communicate with PostgreSQL from Python.

Created a separate database user with the permissions required
by the application.

Moved database credentials into environment variables.

Implemented database connectivity in db.py.

Used dict_row to retrieve database records as dictionaries,
making JSON responses simpler.

Implemented the first course retrieval endpoint and tested
it using Postman.

## Course management

Moved course endpoints into a separate Flask Blueprint
to keep app.py focused on application setup.

Used Flask's g object to reuse a database connection
within a request and close it automatically afterwards.

Implemented course retrieval, individual course lookup
and course creation.

Added input validation for course names, codes and
duration.

Used parameterized queries to prevent SQL injection.

Used PostgreSQL RETURNING to retrieve newly inserted
course records without an additional SELECT query.

Handled duplicate course codes using the database's
unique constraint and transaction rollback.

## Student registration

Created a separate Blueprint for student endpoints.

Added validation for required fields, data types,
name lengths, email format and course IDs.

Checked course existence before inserting a student.

Used the database foreign key as additional protection
against invalid course associations.

Used the unique email constraint to prevent duplicate
student registration.

Added transaction commit and rollback handling.

Used RETURNING to retrieve the newly created student.

## Student retrieval

Implemented endpoints to retrieve all students and
individual students with their course information.

Used SQL JOIN to retrieve related information in a
single query instead of querying courses separately
for each student.

Reused the common SELECT query across both endpoints.

Created a small function to organize course information
inside the student response.

Added handling for nonexistent students and invalid IDs.

Used ORDER BY to return students in a consistent order.

## Students enrolled in a course

Added an endpoint to retrieve students belonging to
a particular course.

Used a WHERE condition on course_id to filter students.

Checked course existence to distinguish an empty
course from a nonexistent course.

## Student updates

Added a PATCH endpoint to modify student details
and change the assigned course.

Moved common student validation into a function
shared by registration and update operations.

Preserved existing fields when only selected
fields were supplied.

Checked course existence before reassignment.

Used a row lock to prevent conflicting updates
from overwriting unrelated student information.

Used transactions to commit successful updates
and roll back failed operations.

## Student deletion

Added a DELETE endpoint with two deletion modes.

The restrict mode prevents deleting students who
are associated with a course.

The delete mode removes the student without affecting
the associated course or other enrolled students.

Restricted deletion is the default behaviour.

Used transactions to commit successful deletions
and roll back failed operations.

## Authentication and authorization

Created a users table to store account credentials
separately from student records.

Implemented HTTP Basic Authentication using Flask.

Used Werkzeug to hash and verify passwords.

Added admin and student roles.

Used Flask before_request to check authentication
and permissions before executing protected endpoints.

Restricted students to their own information
and assigned course.

Created a terminal program for initial account setup.

Created student accounts during registration using
the same database transaction.

Used cascading deletion to remove student accounts
when the corresponding student is deleted.

## Final testing

The Postman Collection Runner completed one iteration in the
`env` environment: 42 tests passed, 0 failed and 0 skipped.
The run duration was 10.228 seconds and the average response
time was 181 ms.

The run verified course retrieval and registration, student retrieval,
course enrollment filtering, student updates and reassignment, invalid
inputs, failed-update rollback, admin and student permissions,
authentication failures, restricted deletion, normal deletion and
removal of the deleted student's login account. The deleted student
returned 404, the deleted credentials returned 401, and the associated
course remained available with status 200.

The run also included the separate manual course-creation request,
which returned 201 and created a persistent course. Avoid rerunning that
request unless another course is intended. The Runner displayed a
`GET /` response but did not persist its response body.

A separate local standard-library HTTP harness run recorded 39 passed,
0 failed across 39 requests. This is distinct from the Postman Runner
result above. The temporary student and login account from that harness
were deleted; the course remained.

## Final assignment verification

All 18 items were checked against the SQL schema, route/authentication code, and the recorded local HTTP and Postman runs.

- [x] Course table and constraints
- [x] Student-to-course foreign key
- [x] Registration validates course association
- [x] Student retrieval includes course information
- [x] Course roster filters by requested course
- [x] Selected student fields can be updated
- [x] Student course can be reassigned
- [x] Restricted deletion preserves enrolled student
- [x] Normal deletion removes student and login account, retaining course
- [x] Failed update rolls back without partial changes
- [x] Administrator permissions
- [x] Student ownership checks
- [x] Student read-only access restrictions
- [x] Password hashing and verification
- [x] Missing and invalid authentication rejection
- [x] SQL schema and seed scripts are present for setup
- [x] Postman v2.1 collection exported
- [x] Testing results saved in `postman/test_results.md`

A fresh-database setup was not run: the configured `student_app` role
does not have `CREATEDB`, and local PostgreSQL administrator access
requires a password that was not available in this session. The README
contains the setup commands, but this clean-database path remains to be
verified with administrator credentials.
