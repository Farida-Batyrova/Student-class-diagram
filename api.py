"""Simple HTTP API for the Student class.

Author: Farida Batyrowa
Student number: 20253832
"""

from flask import Flask, jsonify, request

from student import Student, Course

app = Flask(__name__)
app.json.sort_keys = False  # Keep the fields in the order we write them

# Data is kept in memory, so it resets when the server restarts.
students = {}  # student_id -> Student object
courses = {
    "SE201": Course("SE201", "Object Oriented Programming", 4),
    "SE305": Course("SE305", "Database Systems", 3),
}


def student_to_dict(student):
    """Turn a Student object into a dictionary that can be sent as JSON."""
    return {
        "student_id": student.student_id,
        "name": student.name,
        "email": student.email,
        "age": student.age,
        "gpa": student.gpa,
        "total_credits": student.total_credits(),
        "enrolled_courses": [course.code for course in student.enrolled_courses],
    }


def error(message, status):
    return jsonify({"error": message}), status


def is_integer(value):
    # In Python True and False also count as int, so they are excluded.
    return isinstance(value, int) and not isinstance(value, bool)


def check_data(data):
    """Return an error message, or None if the student data is valid."""
    if not isinstance(data, dict):
        return "A JSON object is required"
    for field in ("name", "email"):
        if not isinstance(data.get(field), str) or not data[field].strip():
            return f"{field} is required and must be text"
    if not is_integer(data.get("age")) or data["age"] <= 0:
        return "age is required and must be a positive integer"
    gpa = data.get("gpa", 0.0)
    if not (is_integer(gpa) or isinstance(gpa, float)) or not 0 <= gpa <= 4:
        return "gpa must be a number between 0 and 4"
    return None


# GET: read data
@app.get("/students")
def list_students():
    return jsonify([student_to_dict(s) for s in students.values()])


@app.get("/students/<int:student_id>")
def get_student(student_id):
    student = students.get(student_id)
    if student is None:
        return error("Student not found", 404)
    return jsonify(student_to_dict(student))


# POST: create a new student
@app.post("/students")
def create_student():
    data = request.get_json(silent=True)
    message = check_data(data)
    if message:
        return error(message, 400)
    student_id = data.get("student_id")
    if not is_integer(student_id) or student_id <= 0:
        return error("student_id is required and must be a positive integer", 400)
    if student_id in students:
        return error("This student_id already exists", 409)

    student = Student(student_id, data["name"], data["email"], data["age"])
    student.gpa = data.get("gpa", 0.0)
    students[student_id] = student
    return jsonify(student_to_dict(student)), 201


# PUT: update an existing student
@app.put("/students/<int:student_id>")
def update_student(student_id):
    student = students.get(student_id)
    if student is None:
        return error("Student not found", 404)
    data = request.get_json(silent=True)
    message = check_data(data)
    if message:
        return error(message, 400)

    student.name = data["name"]
    student.email = data["email"]
    student.age = data["age"]
    student.gpa = data.get("gpa", student.gpa)
    return jsonify(student_to_dict(student))


# DELETE: remove a student
@app.delete("/students/<int:student_id>")
def delete_student(student_id):
    student = students.get(student_id)
    if student is None:
        return error("Student not found", 404)
    for course in list(student.enrolled_courses):
        student.drop(course)  # Also removes the student from the course
    del students[student_id]
    return "", 204


# enroll() and drop() methods of the Student class
@app.post("/students/<int:student_id>/courses/<code>")
def enroll_student(student_id, code):
    student, course = students.get(student_id), courses.get(code)
    if student is None or course is None:
        return error("Student or course not found", 404)
    student.enroll(course)
    return jsonify(student_to_dict(student))


@app.delete("/students/<int:student_id>/courses/<code>")
def drop_course(student_id, code):
    student, course = students.get(student_id), courses.get(code)
    if student is None or course is None:
        return error("Student or course not found", 404)
    student.drop(course)
    return jsonify(student_to_dict(student))


if __name__ == "__main__":
    app.run(port=5000)
