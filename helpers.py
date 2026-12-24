
import re
from datetime import datetime, timezone

from flask import jsonify


def get_utc_timestamp():
    """Return the current UTC time in ISO 8601 format."""

    return datetime.now(timezone.utc).isoformat()


def valid_email(email):
    """Check the basic format of an email address."""

    if not isinstance(email, str):
        return False

    pattern = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"

    return bool(re.fullmatch(pattern, email.strip()))


def valid_password(password):
    """Check the minimum password length."""

    return isinstance(password, str) and len(password) >= 8


def clean_text(value):
    """Remove extra spaces from the beginning and end."""

    if not isinstance(value, str):
        return ""

    return value.strip()


def valid_required_fields(data, fields):
    """Check that each required field contains a non-empty string."""

    if not isinstance(data, dict):
        return False

    return all(
        bool(clean_text(data.get(field)))
        for field in fields
    )


def success_response(message, data=None, status_code=200):
    """Return a standard JSON success response."""

    response = {
        "status": "success",
        "message": message
    }

    if data is not None:
        response["data"] = data

    return jsonify(response), status_code


def error_response(message, status_code=400):
    """Return a standard JSON error response."""

    return jsonify({
        "status": "error",
        "message": message
    }), status_code
