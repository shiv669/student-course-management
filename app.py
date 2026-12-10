from flask import Flask, jsonify
from db import get_db, close_db
from routes.courses import courses
from routes.students import students
from auth import protect_routes

app = Flask(__name__)

app.teardown_appcontext(close_db)
app.before_request(protect_routes)

app.register_blueprint(courses, url_prefix="/api")
app.register_blueprint(students, url_prefix="/api")

@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "application started"}), 200


#@app.route("/api/courses", methods=["GET"])
#def get_courses():
#    conn = get_db()

#    with conn.cursor() as cursor:
#        cursor.execute("select * from courses order by course_id")
#        courses = cursor.fetchall()

#    return jsonify(courses), 200



#@app.route("/api/courses", methods=["GET"])
#def get_courses():
#    conn = connect_db()
#    cursor = conn.cursor()

#    try:
#        cursor.execute("select * from courses order by course_id")
#        courses = cursor.fetchall()

#        return jsonify(courses), 200

#    finally:
#        cursor.close()
#        conn.close() 