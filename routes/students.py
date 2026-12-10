import re

from flask import Blueprint, jsonify, request
from psycopg import Error
from psycopg.errors import UniqueViolation, ForeignKeyViolation
from db import get_db

from auth import insert_account

students = Blueprint("students", __name__)


STUDENT_QUERY = """
    select s.student_id, s.first_name, s.last_name, s.email,
           c.course_id, c.course_name, c.course_code,
           c.course_duration
    from students s
    join courses c
    on s.course_id = c.course_id
"""

def student_details(row):
    course = {
        "course_id": row["course_id"],
        "course_name": row["course_name"],
        "course_code": row["course_code"],
        "course_duration": row["course_duration"]
    }

    student = {
        "student_id": row["student_id"],
        "first_name": row["first_name"],
        "last_name": row["last_name"],
        "email": row["email"],
        "course": course
    }

    return student

def validate_student(data, partial=False):
    if not isinstance(data, dict):
        return "invalid JSON body"

    if len(data) == 0:
        return "request body cannot be empty"

    fields = ["first_name", "last_name", "email", "course_id"]

    if not partial:
        for field in fields:
            if field not in data:
                return field + " is required"

    for field in data:
        if field not in fields:
            return "unknown field: " + field

    for field in ["first_name", "last_name", "email"]:
        if field in data:
            if not isinstance(data[field], str):
                return "invalid " + field

            if "\x00" in data[field]:
                return "invalid " + field

            data[field] = data[field].strip()

    if "first_name" in data:
        if len(data["first_name"]) == 0 or len(data["first_name"]) > 100:
            return "invalid first name"

    if "last_name" in data:
        if len(data["last_name"]) == 0 or len(data["last_name"]) > 100:
            return "invalid last name"

    if "email" in data:
        email = data["email"].lower()

        if len(email) > 254:
            return "email is too long"

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return "invalid email"

        data["email"] = email

    if "course_id" in data:
        course_id = data["course_id"]

        if type(course_id) != int:
            return "course ID must be an integer"

        if course_id <= 0 or course_id > 9999:
            return "invalid course ID"

    return None


@students.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON body"}), 400

    password = data.pop("password", None)

    error = validate_student(data)

    if error is not None:
        return jsonify({"error": error}), 400

    if not isinstance(password, str):
        return jsonify({"error": "Password is required"}), 400

    if len(password) < 12 or len(password) > 128:
        return jsonify({
            "error": "Password must contain 12 to 128 characters"
        }), 400

    first_name = data["first_name"]
    last_name = data["last_name"]
    email = data["email"]
    course_id = data["course_id"]

    conn = get_db()

    try:
        with conn.cursor() as cursor:
            query = "select course_id from courses where course_id = %s"

            cursor.execute(query, (course_id,))
            course = cursor.fetchone()

            if course is None:
                conn.rollback()
                return jsonify({"error": "course not found"}), 404

            query = """
                insert into students
                (first_name, last_name, email, course_id)
                values (%s, %s, %s, %s)
                returning student_id, first_name, last_name, email, course_id
            """

            values = (first_name, last_name, email, course_id)

            cursor.execute(query, values)
            student = cursor.fetchone()

            student_id = student["student_id"]
            username = "student_" + str(student_id)

            insert_account(
                cursor, username, password, "student", student_id
            )

        conn.commit()

        student["username"] = username

        return jsonify(student), 201

    except UniqueViolation as e:
        conn.rollback()

        if e.diag.table_name == "students":
            return jsonify({"error": "email already exists"}), 409

        return jsonify({"error": "account already exists"}), 409

    except ForeignKeyViolation:
        conn.rollback()
        return jsonify({"error": "course not found"}), 404

    except Error:
        conn.rollback()
        raise

@students.route("/students", methods=["GET"])
def get_students():
    conn = get_db()

    with conn.cursor() as cursor:
        query = STUDENT_QUERY + " order by s.student_id"
        cursor.execute(query)
        rows = cursor.fetchall()

    result = []

    for row in rows:
        student = student_details(row)
        result.append(student)

    return jsonify(result), 200

@students.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):
    if student_id <= 0 or student_id > 9999:
        return jsonify({"error": "invalid student ID"}), 400

    conn = get_db()

    with conn.cursor() as cursor:
        query = STUDENT_QUERY + " where s.student_id = %s"
        cursor.execute(query, (student_id,))
        row = cursor.fetchone()

    if row is None:
        return jsonify({"error": "student not found"}), 404

    student = student_details(row)

    return jsonify(student), 200

@students.route("/students/<int:student_id>", methods=["PATCH"])
def update_student(student_id):
    if student_id <= 0 or student_id > 9999:
        return jsonify({"error": "Invalid student ID"}), 400

    data = request.get_json(silent=True)

    error = validate_student(data, partial=True)

    if error is not None:
        return jsonify({"error": error}), 400

    conn = get_db()

    try:
        with conn.cursor() as cursor:
            query = """
                select student_id, first_name, last_name, email, course_id
                from students
                where student_id = %s
                for update
            """

            cursor.execute(query, (student_id,))
            student = cursor.fetchone()

            if student is None:
                conn.rollback()
                return jsonify({"error": "student not found"}), 404

            if "course_id" in data:
                query = "select course_id from courses where course_id = %s"
                cursor.execute(query, (data["course_id"],))
                course = cursor.fetchone()

                if course is None:
                    conn.rollback()
                    return jsonify({"error": "course not found"}), 404

            # Replace only the fields supplied in the request
            for field in data:
                student[field] = data[field]

            query = """
                update students
                set first_name = %s,
                    last_name = %s,
                    email = %s,
                    course_id = %s
                where student_id = %s
                returning student_id, first_name, last_name, email, course_id
            """

            values = (
                student["first_name"],
                student["last_name"],
                student["email"],
                student["course_id"],
                student_id
            )

            cursor.execute(query, values)
            updated_student = cursor.fetchone()

        conn.commit()

        return jsonify(updated_student), 200

    except UniqueViolation:
        conn.rollback()
        return jsonify({"error": "email already exists"}), 409

    except ForeignKeyViolation:
        conn.rollback()
        return jsonify({"error": "course not found"}), 404

    except Error:
        conn.rollback()
        raise

@students.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):
    if student_id <= 0 or student_id > 9999:
        return jsonify({"error": "invalid student ID"}), 400

    mode = request.args.get("mode", "restrict")

    if mode != "delete" and mode != "restrict":
        return jsonify({"error": "invalid deletion mode"}), 400

    conn = get_db()

    try:
        with conn.cursor() as cursor:
            query = """
                select student_id, course_id
                from students
                where student_id = %s
                for update
            """

            cursor.execute(query, (student_id,))
            student = cursor.fetchone()

            if student is None:
                conn.rollback()
                return jsonify({"error": "student not found"}), 404

            if mode == "restrict" and student["course_id"] is not None:
                conn.rollback()
                return jsonify({
                    "error": "student is associated with a course"
                }), 409

            query = "delete from students where student_id = %s"
            cursor.execute(query, (student_id,))

        conn.commit()

        return "", 204

    except Error:
        conn.rollback()
        raise