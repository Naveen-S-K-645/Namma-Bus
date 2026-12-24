from flask import Blueprint, request, jsonify, session

from database.firebase_config import db

passenger_bp = Blueprint("passenger", __name__)


# Check passenger login
def passenger_required():
    return (
        "user_id" in session
        and session.get("role") == "passenger"
    )


def authenticated_required():
    return "user_id" in session


# 1. View all available buses
@passenger_bp.route("/buses", methods=["GET"])
def get_buses():

    if not passenger_required():
        return jsonify({
            "status": "error",
            "message": "Passenger login required."
        }), 401

    try:
        buses = db.reference("buses").get() or {}

        bus_list = []

        for bus_id, bus in buses.items():
            bus_list.append({
                "bus_id": bus_id,
                "bus_number": bus.get("bus_number"),
                "bus_name": bus.get("bus_name"),
                "route_id": bus.get("route_id"),
                "status": bus.get("status", "Unknown")
            })

        return jsonify({
            "status": "success",
            "buses": bus_list
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load buses."
        }), 500


# 2. Search buses
@passenger_bp.route("/search", methods=["GET"])
def search_bus():

    if not passenger_required():
        return jsonify({
            "status": "error",
            "message": "Passenger login required."
        }), 401

    start = request.args.get("from", "").strip().lower()
    destination = request.args.get("to", "").strip().lower()

    if not start or not destination:
        return jsonify({
            "status": "error",
            "message": "Starting point and destination are required."
        }), 400

    if start == destination:
        return jsonify({
            "status": "error",
            "message": "Select two different stops."
        }), 400

    try:
        routes = db.reference("routes").get() or {}
        buses = db.reference("buses").get() or {}

        matching_routes = []

        for route_id, route in routes.items():

            stops = route.get("stops", [])

            stop_names = [
                stop.lower() if isinstance(stop, str)
                else stop.get("name", "").lower()
                for stop in stops
            ]

            if start in stop_names and destination in stop_names:

                if stop_names.index(start) < stop_names.index(destination):

                    for bus_id, bus in buses.items():

                        if bus.get("route_id") == route_id:
                            matching_routes.append({
                                "bus_id": bus_id,
                                "bus_number": bus.get("bus_number"),
                                "bus_name": bus.get("bus_name"),
                                "route_id": route_id,
                                "route_name": route.get("route_name"),
                                "from": start,
                                "to": destination
                            })

        return jsonify({
            "status": "success",
            "buses": matching_routes,
            "results": matching_routes,
            "count": len(matching_routes)
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Bus search failed."
        }), 500


# 3. View route details
@passenger_bp.route("/route/<route_id>", methods=["GET"])
def route_details(route_id):

    if not authenticated_required():
        return jsonify({
            "status": "error",
            "message": "Login required."
        }), 401

    try:
        route = db.reference(
            f"routes/{route_id}"
        ).get()

        if not route:
            return jsonify({
                "status": "error",
                "message": "Route not found."
            }), 404

        return jsonify({
            "status": "success",
            "route": route
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load route."
        }), 500


# 4. View latest conductor update
@passenger_bp.route("/bus/<bus_id>/location", methods=["GET"])
def bus_location(bus_id):

    if not authenticated_required():
        return jsonify({
            "status": "error",
            "message": "Login required."
        }), 401

    try:
        bus = db.reference(f"buses/{bus_id}").get()
        if not bus:
            return jsonify({
                "status": "error",
                "message": "Bus not found."
            }), 404

        route_name = bus.get("route_name")
        route_id = bus.get("route_id")
        if not route_name and route_id:
            route = db.reference(f"routes/{route_id}").get()
            if route:
                route_name = route.get("route_name", "")

        update = db.reference(
            f"bus_updates/{bus_id}/latest"
        ).get()

        bus_info = {
            "bus_id": bus_id,
            "bus_number": bus.get("bus_number"),
            "bus_name": bus.get("bus_name"),
            "route_name": route_name or "Not available"
        }

        if not update:
            return jsonify({
                "status": "success",
                "message": "No conductor update available yet.",
                "bus": bus_info,
                "location": {}
            })

        return jsonify({
            "status": "success",
            "bus": bus_info,
            "location": update
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load bus location."
        }), 500


# 5. View bus status
@passenger_bp.route("/bus/<bus_id>/status", methods=["GET"])
def bus_status(bus_id):

    if not passenger_required():
        return jsonify({
            "status": "error",
            "message": "Passenger login required."
        }), 401

    try:
        update = db.reference(
            f"bus_updates/{bus_id}/latest"
        ).get()

        if not update:
            return jsonify({
                "status": "success",
                "bus_status": "No update available"
            })

        return jsonify({
            "status": "success",
            "bus_status": update.get("status", "Unknown"),
            "current_stop": update.get("current_stop"),
            "message": update.get("message"),
            "updated_at": update.get("updated_at")
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load bus status."
        }), 500


# 6. View passenger notifications
@passenger_bp.route("/notifications", methods=["GET"])
def get_notifications():

    if not passenger_required():
        return jsonify({
            "status": "error",
            "message": "Passenger login required."
        }), 401

    try:
        user_id = session["user_id"]
        user_notifications = db.reference(f"notifications/{user_id}").get() or {}

        notification_list = []
        if isinstance(user_notifications, dict):
            for notif_id, notif in user_notifications.items():
                if isinstance(notif, dict):
                    item = dict(notif)
                    item["notification_id"] = notif_id
                    notification_list.append(item)
            notification_list.reverse()

        return jsonify({
            "status": "success",
            "notifications": notification_list
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load notifications."
        }), 500
