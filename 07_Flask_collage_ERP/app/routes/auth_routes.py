from flask import (
    Blueprint,
    request,
    jsonify,
    session
)

from app.services.auth_service import (
    register_student,
    authenticate_user
)

from app.security.password_utils import hash_password


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth"
)


@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    required_fields = [
        "full_name",
        "email",
        "password",
        "enrollment_number",
        "department",
        "semester"
    ]

    for field in required_fields:
        if field not in data or data[field] in (None, ""):
            return jsonify({
                "success": False,
                "message": f"{field} is required"
            }), 400

    full_name = data["full_name"].strip()
    email = data["email"].strip().lower()
    password = data["password"]
    enrollment_number = data["enrollment_number"].strip()
    department = data["department"].strip()

    try:
        semester = int(data["semester"])
    except (ValueError, TypeError):
        return jsonify({
            "success": False,
            "message": "Semester must be a valid number"
        }), 400

    if not 1 <= semester <= 12:
        return jsonify({
            "success": False,
            "message": "Invalid semester"
        }), 400

    if len(password) < 10:
        return jsonify({
            "success": False,
            "message": "Password must contain at least 10 characters"
        }), 400

    if len(password.encode("utf-8")) > 72:
        return jsonify({
            "success": False,
            "message": "Password exceeds the supported length"
        }), 400

    try:

        result = register_student(
            full_name,
            email,
            password,
            enrollment_number,
            department,
            semester
        )

        status_code = 201 if result["success"] else 409

        return jsonify(result), status_code

    except Exception:
        return jsonify({
            "success": False,
            "message": "Registration could not be completed"
        }), 500


@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "")
    password = data.get("password", "")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "success": False,
            "message": "Invalid request"
        }), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required"
        }), 400

    try:
        user = authenticate_user(email, password)

    except Exception:
        return jsonify({
            "success": False,
            "message": "Login could not be completed"
        }), 500

    if not user:
        return jsonify({
            "success": False,
            "message": "Invalid email or password"
        }), 401

    # Prevent session fixation
    session.clear()

    # Store only the user ID
    session["user_id"] = user["id"]

    session.permanent = True

    return jsonify({
        "success": True,
        "message": "Login successful",
        "user": user
    }), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "success": True,
        "message": "Logout successful"
    }), 200