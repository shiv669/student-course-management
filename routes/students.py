import re

from flask import Blueprint, jsonify, request
from psycopg import Error
from psycopg.errors import UniqueViolation, ForeignKeyViolation
from db import get_db

students = Blueprint("students", __name__)

@students.route("/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    fields = ["first_name", "last_name", "email", "course_id"]

    for field in fields:
        if field not in data:
            return jsonify({"error": field + " is required"}), 400

    for field in data:
        if field not in fields:
            return jsonify({"error": "unknown field: " + field}), 400

    for field in ["first_name", "last_name", "email"]:
        if not isinstance(data[field], str):
            return jsonify({"error": "invalid " + field}), 400

        if "\x00" in data[field]:
            return jsonify({"error": "invalid " + field}), 400

    first_name = data["first_name"].strip()
    last_name = data["last_name"].strip()
    email = data["email"].strip().lower()
    course_id = data["course_id"]

    if len(first_name) == 0 or len(first_name) > 100:
        return jsonify({"error": "invalid first name"}), 400

    if len(last_name) == 0 or len(last_name) > 100:
        return jsonify({"error": "invalid last name"}), 400

    if len(email) > 254:
        return jsonify({"error": "email is too long"}), 400

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "invalid email"}), 400

    if type(course_id) != int:
        return jsonify({"error": "course ID must be an integer"}), 400

    if course_id <= 0 or course_id > 9999:
        return jsonify({"error": "invalid course ID"}), 400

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
                returning *
            """

            values = (first_name, last_name, email, course_id)

            cursor.execute(query, values)
            student = cursor.fetchone()

        conn.commit()

        return jsonify(student), 201

    except UniqueViolation:
        conn.rollback()
        return jsonify({"error": "email already exists"}), 409

    except ForeignKeyViolation:
        conn.rollback()
        return jsonify({"error": "course not found"}), 404

    except Error:
        conn.rollback()
        raise