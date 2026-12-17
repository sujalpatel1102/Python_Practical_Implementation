
from flask import Flask, jsonify, request

app = Flask(__name__)


students = {
    1: {
        "id": 1,
        "name": "Sujal",
        "course": "Computer Engineering",
        "semester": 7
    },
    2: {
        "id": 2,
        "name": "Rahul",
        "course": "Information Technology",
        "semester": 6
    },
    3: {
        "id": 3,
        "name": "Amit",
        "course": "Computer Engineering",
        "semester": 5
    }
}



def validate_student_data(data, partial=False):

    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    if not data:
        return "Request body cannot be empty"

    allowed_fields = {"name", "course", "semester"}

    # Reject unexpected fields
    if not set(data.keys()).issubset(allowed_fields):
        return "Invalid fields provided"

    required_fields = {"name", "course", "semester"}


    if not partial and set(data.keys()) != required_fields:
        return "Name, course and semester are required"

    for field in data:

        value = data[field]

        if field == "name":
            if not isinstance(value, str) or not value.strip():
                return "Name must be a non-empty string"

        elif field == "course":
            if not isinstance(value, str) or not value.strip():
                return "Course must be a non-empty string"

        elif field == "semester":
            if type(value) is not int or not 1 <= value <= 8:
                return "Semester must be an integer between 1 and 8"

    return None


@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "status": "success",
        "message": "Welcome to Student Management API",
        "available_endpoints": [
            "GET /students",
            "GET /students/<student_id>",
            "POST /students",
            "PUT /students/<student_id>",
            "PATCH /students/<student_id>",
            "DELETE /students/<student_id>"
        ]
    }), 200



@app.route("/students", methods=["GET"])
def get_students():

    return jsonify({
        "status": "success",
        "count": len(students),
        "data": list(students.values())
    }), 200



@app.route("/students/<int:student_id>", methods=["GET"])
def get_student(student_id):

    student = students.get(student_id)

    if student is None:
        return jsonify({
            "status": "error",
            "message": "Student not found"
        }), 404

    return jsonify({
        "status": "success",
        "data": student
    }), 200



@app.route("/students", methods=["POST"])
def create_student():

    data = request.get_json(silent=True)

    error = validate_student_data(data)

    if error:
        return jsonify({
            "status": "error",
            "message": error
        }), 400

    # Generate new ID
    new_id = max(students.keys(), default=0) + 1

    new_student = {
        "id": new_id,
        "name": data["name"].strip(),
        "course": data["course"].strip(),
        "semester": data["semester"]
    }

    students[new_id] = new_student

    return jsonify({
        "status": "success",
        "message": "Student created successfully",
        "data": new_student
    }), 201



@app.route("/students/<int:student_id>", methods=["PUT"])
def update_student(student_id):

    student = students.get(student_id)

    if student is None:
        return jsonify({
            "status": "error",
            "message": "Student not found"
        }), 404

    data = request.get_json(silent=True)

    error = validate_student_data(data)

    if error:
        return jsonify({
            "status": "error",
            "message": error
        }), 400

    student.update({
        "name": data["name"].strip(),
        "course": data["course"].strip(),
        "semester": data["semester"]
    })

    return jsonify({
        "status": "success",
        "message": "Student updated successfully",
        "data": student
    }), 200



@app.route("/students/<int:student_id>", methods=["PATCH"])
def patch_student(student_id):

    student = students.get(student_id)

    if student is None:
        return jsonify({
            "status": "error",
            "message": "Student not found"
        }), 404

    data = request.get_json(silent=True)

    error = validate_student_data(data, partial=True)

    if error:
        return jsonify({
            "status": "error",
            "message": error
        }), 400

    for field, value in data.items():

        if isinstance(value, str):
            value = value.strip()

        student[field] = value

    return jsonify({
        "status": "success",
        "message": "Student partially updated successfully",
        "data": student
    }), 200



@app.route("/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id):

    if student_id not in students:
        return jsonify({
            "status": "error",
            "message": "Student not found"
        }), 404

    deleted_student = students.pop(student_id)

    return jsonify({
        "status": "success",
        "message": "Student deleted successfully",
        "data": deleted_student
    }), 200



if __name__ == "__main__":
    app.run(debug=True)
