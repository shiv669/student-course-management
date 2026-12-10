from getpass import getpass

from flask import request, jsonify, g
from werkzeug.security import generate_password_hash, check_password_hash
from psycopg.errors import UniqueViolation, ForeignKeyViolation

from db import get_db, connect_db

def unauthorized():
    response = jsonify({"error": "invalid username or password"})
    response.status_code = 401

    response.headers["WWW-Authenticate"] = 'Basic realm="Student Management"'

    return response


def forbidden():
    return jsonify({"error": "access denied"}), 403


def protect_routes():
    if request.endpoint is None or request.endpoint == "home":
        return None

    auth = request.authorization

    if auth is None or auth.type != "basic":
        return unauthorized()

    username = auth.username
    password = auth.password

    if not username or not password:
        return unauthorized()

    if len(username) > 50 or len(password) > 128:
        return unauthorized()

    conn = get_db()

    with conn.cursor() as cursor:
        query = """
            select username, password_hash, role, student_id
            from users
            where username = %s
        """

        cursor.execute(query, (username,))
        user = cursor.fetchone()

    if user is None:
        return unauthorized()

    if not check_password_hash(user["password_hash"], password):
        return unauthorized()

    g.user = {
        "username": user["username"],
        "role": user["role"],
        "student_id": user["student_id"]
    }

    if user["role"] == "admin":
        return None

    if user["role"] == "student":
        if request.endpoint == "students.get_student":
            student_id = request.view_args["student_id"]

            if student_id == user["student_id"]:
                return None

        if request.endpoint == "courses.get_course":
            return None

    return forbidden()

def insert_account(cursor, username, password, role, student_id):
    password_hash = generate_password_hash(password)

    query = """
        INSERT INTO users
        (username, password_hash, role, student_id)
        VALUES (%s, %s, %s, %s)
    """

    values = (username, password_hash, role, student_id)

    cursor.execute(query, values)


def create_account():
    role = input("Enter role (admin/student): ").strip().lower()

    if role == "admin":
        username = "admin"
        student_id = None

    elif role == "student":
        try:
            student_id = int(input("Enter student ID: "))
        except ValueError:
            print("Invalid student ID")
            return

        if student_id <= 0 or student_id > 2147483647:
            print("Invalid student ID")
            return

        username = "student_" + str(student_id)

    else:
        print("Invalid role")
        return

    password = getpass("Enter password: ")

    if len(password) < 12 or len(password) > 128:
        print("Password must contain 12 to 128 characters")
        return

    confirm = getpass("Confirm password: ")

    if password != confirm:
        print("Passwords do not match")
        return

    try:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                insert_account(
                    cursor, username, password, role, student_id
                )

        print("Account created")
        print("Username:", username)

    except UniqueViolation:
        print("Account already exists")

    except ForeignKeyViolation:
        print("Student does not exist")


if __name__ == "__main__":
    create_account()