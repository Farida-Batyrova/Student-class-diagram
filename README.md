# Student Class Diagram - Python

**Name:** Farida Batyrowa
**Student number:** 20253832

This project maps a Student class diagram to Python code.

## Classes

| Class | Attributes | Methods |
| --- | --- | --- |
| Student | student_id, name, email, age, gpa, enrolled_courses | enroll(), drop(), total_credits(), display_info() |
| Course | code, title, credits, students | add_student(), remove_student(), student_count() |

Relationship: a student can enroll in many courses, and a course can have many students (many-to-many association).

## Diagram to code mapping

- Class -> `class`
- Attribute -> `self.xxx` variables inside `__init__`
- Operation (method) -> functions inside the class
- Association -> a list inside a class that holds objects of the other class

## Run

```
python main.py
```

## Graphical interface

`gui.py` is a simple window made with Tkinter. It uses the same `Student` and `Course` classes.

```
python gui.py
```

| Part of the window | Class diagram |
| --- | --- |
| Form (ID, name, email, age, GPA) | `Student` attributes |
| Students table | `Student` objects, with `total_credits()` |
| Enroll and Drop buttons | `enroll()` and `drop()` |
| Course list | `Course` objects |

Tkinter comes with Python, so nothing extra needs to be installed on Windows.
Data is kept in memory, so it resets when the window is closed.

## HTTP API

`api.py` is a simple Flask API that uses the `Student` and `Course` classes.
Data is kept in memory, so it resets when the server restarts.

```
pip install -r requirements.txt
python api.py
```

The server runs at `http://127.0.0.1:5000`.

| Method | URL | What it does | Success code |
| --- | --- | --- | --- |
| GET | /students | List all students | 200 |
| GET | /students/{id} | Get one student | 200 |
| POST | /students | Create a student | 201 |
| PUT | /students/{id} | Update a student | 200 |
| DELETE | /students/{id} | Delete a student | 204 |
| POST | /students/{id}/courses/{code} | Enroll in a course | 200 |
| DELETE | /students/{id}/courses/{code} | Drop a course | 200 |

Available courses: `SE201`, `SE305`.

Error codes: 400 (invalid data), 404 (not found), 409 (student already exists).

Example body for POST and PUT (PUT takes the id from the URL):

```json
{
  "student_id": 20253832,
  "name": "Farida Batyrowa",
  "email": "farida@example.com",
  "age": 21,
  "gpa": 3.4
}
```
