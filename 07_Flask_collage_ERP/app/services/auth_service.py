from app.database.connection import get_db_connection
from app.security.password_utils import hash_password, verify_password


def register_student(
    full_name,
    email,
    password,
    enrollment_number,
    department,
    semester
):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        # Check whether email already exists
        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            return {
                "success": False,
                "message": "Registration could not be completed"
            }

        # Generate password hash
        password_hash = hash_password(password)

        # Insert user
        cursor.execute(
            """
            INSERT INTO users
            (full_name, email, password_hash, role)
            VALUES (%s, %s, %s, %s)
            """,
            (
                full_name,
                email,
                password_hash,
                "student"
            )
        )

        user_id = cursor.lastrowid

        # Insert student profile
        cursor.execute(
            """
            INSERT INTO students
            (user_id, enrollment_number, department, semester)
            VALUES (%s, %s, %s, %s)
            """,
            (
                user_id,
                enrollment_number,
                department,
                semester
            )
        )

        connection.commit()

        return {
            "success": True,
            "message": "Student registered successfully",
            "user_id": user_id
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def authenticate_user(email, password):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute(
            """
            SELECT id, full_name, email,
                   password_hash, role, is_active
            FROM users
            WHERE email = %s
            """,
            (email,)
        )

        user = cursor.fetchone()

        if not user:
            return None

        if not user["is_active"]:
            return None

        password_valid = verify_password(
            password,
            user["password_hash"]
        )

        if not password_valid:
            return None

        # Never return the password hash
        return {
            "id": user["id"],
            "full_name": user["full_name"],
            "email": user["email"],
            "role": user["role"]
        }

    finally:
        cursor.close()
        connection.close()