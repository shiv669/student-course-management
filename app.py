from flask import Flask, jsonify
from db import connect_db

app = Flask(__name__)

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "application started"}), 200

@app.route("/api/courses", methods=["GET"])
def get_courses():
    conn = connect_db()
    cursor = conn.cursor()

    try:
        cursor.execute("select * from courses order by course_id")
        courses = cursor.fetchall()

        return jsonify(courses), 200

    finally:
        cursor.close()
        conn.close()