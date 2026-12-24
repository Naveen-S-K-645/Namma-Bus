from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
import re
import uuid

from database.firebase_config import db

auth_bp = Blueprint("auth", __name__)


# Validate email
def valid_email(email):
    pattern = r"^[\w.+-]+@[\w-]+\.[\w.-]+$"
    return bool(re.match(pattern, email))


# Passenger registration
@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "status": "error",
            "message": "All fields are required."
        }), 400

    if not valid_email(email):
        return jsonify({
            "status": "error",
            "message": "Enter a valid email address."
        }), 400

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    try:
        users_ref = db.reference("users")

        # Check whether email already exists
        users = users_ref.get() or {}

        for user in users.values():
            if user.get("email") == email:
                return jsonify({
                    "status": "error",
                    "message": "Email already registered."
                }), 409

        user_id = str(uuid.uuid4())

        user_data = {
            "user_id": user_id,
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
            "role": "passenger",
            "active": True
        }

        users_ref.child(user_id).set(user_data)

        return jsonify({
            "status": "success",
            "message": "Passenger registered successfully."
        }), 201

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Registration failed. Check database connection."
        }), 500


# User login
@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "status": "error",
            "message": "Email and password are required."
        }), 400

    try:
        users = db.reference("users").get() or {}

        for user_id, user in users.items():

            if user.get("email") == email:

                if not user.get("active", False):
                    return jsonify({
                        "status": "error",
                        "message": "Your account is inactive."
                    }), 403

                if check_password_hash(
                    user.get("password", ""),
                    password
                ):

                    session.clear()

                    session["user_id"] = user_id
                    session["role"] = user["role"]
                    session["name"] = user["name"]

                    return jsonify({
                        "status": "success",
                        "message": "Login successful.",
                        "user": {
                            "id": user_id,
                            "name": user["name"],
                            "email": user["email"],
                            "role": user["role"]
                        }
                    }), 200

                break

        return jsonify({
            "status": "error",
            "message": "Invalid email or password."
        }), 401

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Login failed. Try again."
        }), 500


# Check current login
@auth_bp.route("/me", methods=["GET"])
def current_user():

    if "user_id" not in session:
        return jsonify({
            "status": "error",
            "message": "Please log in."
        }), 401

    return jsonify({
        "status": "success",
        "user": {
            "id": session["user_id"],
            "name": session["name"],
            "role": session["role"]
        }
    })


# User logout
@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "status": "success",
        "message": "Logged out successfully."
    })
