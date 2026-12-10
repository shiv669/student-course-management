from flask import Blueprint, jsonify, request, g
from psycopg.errors import UniqueViolation
from db import get_db

courses = Blueprint("courses", __name__)

@courses.route("/courses", methods=["GET"])
def get_courses():
    conn = get_db()

    with conn.cursor() as cursor:
        cursor.execute("select * from courses order by course_id")
        rows = cursor.fetchall()

    return jsonify(rows), 200

@courses.route("/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    if course_id <= 0 or course_id > 9999:
        return jsonify({"error": "Invalid course ID"}), 400

    conn = get_db()

    with conn.cursor() as cursor:
        if g.user["role"] == "student":
            query = """
                select c.*
                from courses c
                join students s
                on c.course_id = s.course_id
                where c.course_id = %s
                and s.student_id = %s
            """

            cursor.execute(query, (course_id, g.user["student_id"]))
            course = cursor.fetchone()

            if course is None:
                return jsonify({"error": "access denied"}), 403

        else:
            query = "select * from courses where course_id = %s"
            cursor.execute(query, (course_id,))
            course = cursor.fetchone()

            if course is None:
                return jsonify({"error": "course not found"}), 404

    return jsonify(course), 200

@courses.route("/courses", methods=["POST"])
def add_course():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "invalid JSON body"}), 400

    fields = ["course_name", "course_code", "course_duration"]

    for field in fields:
        if field not in data:
            return jsonify({"error": field + " is required"}), 400

    course_name = data["course_name"]
    course_code = data["course_code"]
    course_duration = data["course_duration"]

    if not isinstance(course_name, str):
        return jsonify({"error": "invalid course name"}), 400

    if not isinstance(course_code, str):
        return jsonify({"error": "invalid course code"}), 400

    course_name = course_name.strip()
    course_code = course_code.strip()

    if len(course_name) == 0 or len(course_name) > 100:
        return jsonify({"error": "invalid course name length"}), 400

    if len(course_code) == 0 or len(course_code) > 20:
        return jsonify({"error": "invalid course code length"}), 400

    if type(course_duration) != int:
        return jsonify({"error": "course duration must be an integer"}), 400

    if course_duration <= 0 or course_duration > 9999:
        return jsonify({"error": "invalid course duration"}), 400

    conn = get_db()

    try:
        with conn.cursor() as cursor:
            query = """
                insert into courses
                (course_name, course_code, course_duration)
                values (%s, %s, %s)
                returning *
            """

            values = (course_name, course_code, course_duration)

            cursor.execute(query, values)
            course = cursor.fetchone()

        conn.commit()

        return jsonify(course), 201

    except UniqueViolation:
        conn.rollback()
        return jsonify({"error": "course code already exists"}), 409

@courses.route("/courses/<int:course_id>/students", methods=["GET"])
def get_course_students(course_id):
    if course_id <= 0 or course_id > 9999:
        return jsonify({"error": "invalid course ID"}), 400

    conn = get_db()

    with conn.cursor() as cursor:
        query = "select course_id from courses where course_id = %s"
        cursor.execute(query, (course_id,))
        course = cursor.fetchone()

        if course is None:
            return jsonify({"error": "course not found"}), 404

        query = """
            select student_id, first_name, last_name, email, course_id
            from students
            where course_id = %s
            order by student_id
        """

        cursor.execute(query, (course_id,))
        rows = cursor.fetchall()

    return jsonify(rows), 200