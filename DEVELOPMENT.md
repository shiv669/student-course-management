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