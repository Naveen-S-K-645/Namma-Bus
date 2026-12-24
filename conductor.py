from flask import Blueprint, request, jsonify, session
from datetime import datetime, timezone

from database.firebase_config import db

conductor_bp = Blueprint("conductor", __name__)


# Check conductor login
def conductor_required():
    return (
        "user_id" in session
        and session.get("role") == "conductor"
    )


# 1. View assigned bus
@conductor_bp.route("/my-bus", methods=["GET"])
def my_bus():

    if not conductor_required():
        return jsonify({
            "status": "error",
            "message": "Conductor login required."
        }), 401

    try:
        conductor_id = session["user_id"]

        conductor = db.reference(
            f"users/{conductor_id}"
        ).get()

        if not conductor:
            return jsonify({
                "status": "error",
                "message": "Conductor account not found."
            }), 404

        if not conductor.get("active", True):
            return jsonify({
                "status": "error",
                "message": "Your account is inactive."
            }), 403

        bus_id = conductor.get("assigned_bus")

        if not bus_id:
            return jsonify({
                "status": "error",
                "message": "No bus assigned to this conductor."
            }), 404

        bus = db.reference(
            f"buses/{bus_id}"
        ).get()

        if not bus:
            return jsonify({
                "status": "error",
                "message": "Assigned bus not found."
            }), 404

        bus_data = dict(bus)
        bus_data["bus_id"] = bus_id

        route_id = bus_data.get("route_id")
        route = db.reference(f"routes/{route_id}").get() if route_id else None

        if route and not bus_data.get("route_name"):
            bus_data["route_name"] = route.get("route_name", "")

        latest_update = db.reference(f"bus_updates/{bus_id}/latest").get()

        return jsonify({
            "status": "success",
            "bus_id": bus_id,
            "bus": bus_data,
            "route": route,
            "latest": latest_update
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load assigned bus."
        }), 500


# 2. Submit current bus location manually
@conductor_bp.route("/update-location", methods=["POST"])
def update_location():

    if not conductor_required():
        return jsonify({
            "status": "error",
            "message": "Conductor login required."
        }), 401

    data = request.get_json(silent=True) or {}

    current_stop = data.get("current_stop", "").strip()
    message = data.get("message", "").strip()

    if not current_stop:
        return jsonify({
            "status": "error",
            "message": "Current stop is required."
        }), 400

    try:
        conductor_id = session["user_id"]

        conductor = db.reference(
            f"users/{conductor_id}"
        ).get()

        if not conductor or conductor.get("role") != "conductor":
            return jsonify({
                "status": "error",
                "message": "Invalid conductor account."
            }), 403

        if not conductor.get("active", True):
            return jsonify({
                "status": "error",
                "message": "Your account is inactive."
            }), 403

        bus_id = conductor.get("assigned_bus")

        if not bus_id:
            return jsonify({
                "status": "error",
                "message": "No bus assigned."
            }), 400

        bus = db.reference(f"buses/{bus_id}").get()

        if not bus:
            return jsonify({
                "status": "error",
                "message": "Assigned bus not found."
            }), 404

        route_id = bus.get("route_id")
        if not route_id:
            return jsonify({
                "status": "error",
                "message": "No route assigned to this bus."
            }), 400

        route = db.reference(f"routes/{route_id}").get()

        if not route:
            return jsonify({
                "status": "error",
                "message": "Bus route not found."
            }), 404

        stops = route.get("stops", [])

        stop_names = [
            stop if isinstance(stop, str)
            else stop.get("name", "")
            for stop in stops
        ]

        if not stop_names:
            all_stops = db.reference("stops").get() or {}
            stop_names = [
                s.get("stop_name", "")
                for s in all_stops.values()
                if s.get("route_id") == route_id and s.get("stop_name")
            ]

        if current_stop not in stop_names:
            return jsonify({
                "status": "error",
                "message": "Selected stop does not belong to this bus route."
            }), 400

        updated_at = datetime.now(
            timezone.utc
        ).isoformat()

        existing_latest = db.reference(
            f"bus_updates/{bus_id}/latest"
        ).get() or {}

        update_data = {
            "bus_id": bus_id,
            "current_stop": current_stop,
            "status": existing_latest.get("status", "On Time"),
            "message": message,
            "updated_by": conductor_id,
            "updated_at": updated_at
        }

        # Save latest update
        db.reference(
            f"bus_updates/{bus_id}/latest"
        ).set(update_data)

        # Save update history
        db.reference(
            f"bus_updates/{bus_id}/history"
        ).push(update_data)

        return jsonify({
            "status": "success",
            "message": "Bus location updated successfully.",
            "update": update_data
        }), 200

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to update bus location."
        }), 500


# 3. Update bus running status
@conductor_bp.route("/update-status", methods=["POST"])
def update_status():

    if not conductor_required():
        return jsonify({
            "status": "error",
            "message": "Conductor login required."
        }), 401

    data = request.get_json(silent=True) or {}

    status = data.get("status", "").strip()

    allowed_status = [
        "On Time",
        "Delayed",
        "Reached Stop",
        "Started Journey",
        "Completed Journey"
    ]

    if status not in allowed_status:
        return jsonify({
            "status": "error",
            "message": "Invalid bus status."
        }), 400

    try:
        conductor_id = session["user_id"]

        conductor = db.reference(
            f"users/{conductor_id}"
        ).get()

        if not conductor:
            return jsonify({
                "status": "error",
                "message": "Conductor account not found."
            }), 404

        if not conductor.get("active", True):
            return jsonify({
                "status": "error",
                "message": "Your account is inactive."
            }), 403

        bus_id = conductor.get("assigned_bus")

        if not bus_id:
            return jsonify({
                "status": "error",
                "message": "No bus assigned."
            }), 400

        if not db.reference(f"buses/{bus_id}").get():
            return jsonify({
                "status": "error",
                "message": "Assigned bus not found."
            }), 404

        update_data = {
            "bus_id": bus_id,
            "status": status,
            "updated_by": conductor_id,
            "updated_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        db.reference(
            f"bus_updates/{bus_id}/latest"
        ).update(update_data)

        return jsonify({
            "status": "success",
            "message": "Bus status updated successfully."
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to update bus status."
        }), 500
