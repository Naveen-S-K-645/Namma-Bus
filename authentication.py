
from functools import wraps
from flask import session, jsonify


def login_required(view_function):
    """
    Allow access only to logged-in users.
    """

    @wraps(view_function)
    def wrapped(*args, **kwargs):

        if not session.get("user_id"):
            return jsonify({
                "status": "error",
                "message": "Please login first."
            }), 401

        return view_function(*args, **kwargs)

    return wrapped


def role_required(*allowed_roles):
    """
    Allow access only to users with specified roles.

    Example:
    @role_required("admin")
    @role_required("conductor")
    """

    def decorator(view_function):

        @wraps(view_function)
        def wrapped(*args, **kwargs):

            if not session.get("user_id"):
                return jsonify({
                    "status": "error",
                    "message": "Please login first."
                }), 401

            user_role = session.get("role")

            if user_role not in allowed_roles:
                return jsonify({
                    "status": "error",
                    "message": "You do not have permission to access this resource."
                }), 403

            return view_function(*args, **kwargs)

        return wrapped

    return decorator


def current_user_id():
    """Return the logged-in user's ID."""

    return session.get("user_id")


def current_user_role():
    """Return the logged-in user's role."""

    return session.get("role")
