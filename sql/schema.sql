CREATE TABLE courses (
    course_id SERIAL PRIMARY KEY,
    course_name VARCHAR(100) NOT NULL,
    course_code VARCHAR(20) UNIQUE NOT NULL,
    course_duration INT NOT NULL CHECK (course_duration > 0)
);

CREATE TABLE students (
    student_id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    course_id INT NOT NULL REFERENCES courses(course_id)
);

CREATE INDEX idx_student_course ON students(course_id);

CREATE TABLE users (
    username VARCHAR(50) PRIMARY KEY,
    password_hash TEXT NOT NULL,
    role VARCHAR(10) NOT NULL,
    student_id INT UNIQUE REFERENCES students(student_id)
        ON DELETE CASCADE,

    CHECK (role IN ('admin', 'student')),

    CHECK (
        (role = 'admin' AND student_id IS NULL)
        OR
        (role = 'student' AND student_id IS NOT NULL)
    )
);

GRANT SELECT, INSERT, UPDATE, DELETE
ON TABLE public.courses, public.students
TO student_app;

GRANT SELECT, INSERT ON TABLE public.users TO student_app;

GRANT USAGE, SELECT
ON SEQUENCE public.courses_course_id_seq, public.students_student_id_seq
TO student_app;