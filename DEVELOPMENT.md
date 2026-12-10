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