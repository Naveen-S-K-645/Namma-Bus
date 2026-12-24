from flask import Blueprint, request, jsonify, session
from werkzeug.security import generate_password_hash
import uuid

from database.firebase_config import db

admin_bp = Blueprint("admin", __name__)


# Check admin authorization
def admin_required():
    return (
        "user_id" in session
        and session.get("role") == "admin"
    )


def _sync_route_stops(route_id):
    """Rebuild a route's stops array from the stops collection ordered by sequence_number."""
    route_ref = db.reference(f"routes/{route_id}")
    route = route_ref.get()
    if not route:
        return

    all_stops = db.reference("stops").get() or {}
    route_stops = [
        stop for stop in all_stops.values()
        if stop.get("route_id") == route_id
    ]
    route_stops.sort(key=lambda s: int(s.get("sequence_number", 0)))

    if route_stops:
        route_ref.update({
            "stops": [s.get("stop_name", "") for s in route_stops if s.get("stop_name")]
        })
    else:
        start_point = route.get("start_point", "").strip()
        end_point = route.get("end_point", "").strip()
        fallback_stops = [p for p in (start_point, end_point) if p]
        route_ref.update({"stops": fallback_stops})


# 1. Admin dashboard
@admin_bp.route("/dashboard", methods=["GET"])
def dashboard():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        buses = db.reference("buses").get() or {}
        users = db.reference("users").get() or {}
        routes = db.reference("routes").get() or {}
        stops = db.reference("stops").get() or {}

        passengers = sum(
            1 for user in users.values()
            if user.get("role") == "passenger"
        )

        conductors = sum(
            1 for user in users.values()
            if user.get("role") == "conductor"
        )

        return jsonify({
            "status": "success",
            "admin_name": session.get("name", "Admin"),
            "total_buses": len(buses),
            "total_routes": len(routes),
            "total_stops": len(stops),
            "total_users": len(users),
            "total_passengers": passengers,
            "total_conductors": conductors
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load dashboard."
        }), 500


# 2. Add a new bus
@admin_bp.route("/add-bus", methods=["POST"])
def add_bus():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    data = request.get_json(silent=True) or {}

    bus_number = data.get("bus_number", "").strip()
    bus_name = data.get("bus_name", "").strip()
    registration_number = data.get("registration_number", "").strip()
    bus_type = data.get("bus_type", "").strip()
    route_id = (data.get("route_id") or "").strip()

    if not bus_number:
        return jsonify({
            "status": "error",
            "message": "Bus number is required."
        }), 400

    try:
        if route_id:
            route = db.reference(f"routes/{route_id}").get()
            if not route:
                return jsonify({
                    "status": "error",
                    "message": "Selected route does not exist."
                }), 404

        buses_ref = db.reference("buses")
        buses = buses_ref.get() or {}

        for bus in buses.values():
            if bus.get("bus_number", "").lower() == bus_number.lower():
                return jsonify({
                    "status": "error",
                    "message": "Bus number already exists."
                }), 409

        bus_id = "BUS_" + uuid.uuid4().hex[:10]

        bus_data = {
            "id": bus_id,
            "bus_id": bus_id,
            "bus_number": bus_number,
            "bus_name": bus_name,
            "registration_number": registration_number,
            "bus_type": bus_type,
            "route_id": route_id,
            "status": "Active"
        }

        buses_ref.child(bus_id).set(bus_data)

        return jsonify({
            "status": "success",
            "message": "Bus added successfully.",
            "bus": bus_data
        }), 201

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to add bus."
        }), 500


# 3. View all buses
@admin_bp.route("/buses", methods=["GET"])
def get_all_buses():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        buses = db.reference("buses").get() or {}

        bus_list = []
        for bus_id, bus in buses.items():
            bus_item = dict(bus)
            bus_item["id"] = bus_id
            bus_item["bus_id"] = bus_id
            bus_list.append(bus_item)

        return jsonify({
            "status": "success",
            "buses": bus_list
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load buses."
        }), 500


# 3b. Delete a bus
@admin_bp.route("/delete-bus/<bus_id>", methods=["DELETE"])
def delete_bus(bus_id):

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        bus_ref = db.reference(f"buses/{bus_id}")
        if not bus_ref.get():
            return jsonify({
                "status": "error",
                "message": "Bus not found."
            }), 404

        bus_ref.delete()

        # Unassign this bus from any conductor and clean up its updates
        users = db.reference("users").get() or {}
        for user_id, user in users.items():
            if user.get("assigned_bus") == bus_id:
                db.reference(f"users/{user_id}").update({"assigned_bus": None})

        db.reference(f"bus_updates/{bus_id}").delete()

        return jsonify({
            "status": "success",
            "message": "Bus deleted successfully."
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to delete bus."
        }), 500


# 4. Add a new route
@admin_bp.route("/add-route", methods=["POST"])
def add_route():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    data = request.get_json(silent=True) or {}

    route_number = data.get("route_number", "").strip()
    route_name = data.get("route_name", "").strip()
    start_point = data.get("start_point", "").strip()
    end_point = data.get("end_point", "").strip()
    description = data.get("description", "").strip()
    stops = data.get("stops")

    if not route_name:
        return jsonify({
            "status": "error",
            "message": "Route name is required."
        }), 400

    if isinstance(stops, list):
        clean_stops = [
            stop.strip() for stop in stops
            if isinstance(stop, str) and stop.strip()
        ]
        if len(clean_stops) < 2 or len(clean_stops) != len(stops):
            return jsonify({
                "status": "error",
                "message": "A route must contain at least two valid stops."
            }), 400
    else:
        if not start_point or not end_point:
            return jsonify({
                "status": "error",
                "message": "Starting point and destination are required."
            }), 400
        clean_stops = [start_point, end_point]

    try:
        route_id = "ROUTE_" + uuid.uuid4().hex[:10]

        route_data = {
            "id": route_id,
            "route_id": route_id,
            "route_number": route_number,
            "route_name": route_name,
            "start_point": start_point or clean_stops[0],
            "end_point": end_point or clean_stops[-1],
            "description": description,
            "stops": clean_stops
        }

        db.reference(f"routes/{route_id}").set(route_data)

        return jsonify({
            "status": "success",
            "message": "Route added successfully.",
            "route": route_data
        }), 201

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to add route."
        }), 500


# 5. View all routes
@admin_bp.route("/routes", methods=["GET"])
def get_routes():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        routes = db.reference("routes").get() or {}

        route_list = []
        for route_id, route in routes.items():
            route_item = dict(route)
            route_item["id"] = route_id
            route_item["route_id"] = route_id
            route_list.append(route_item)

        return jsonify({
            "status": "success",
            "routes": route_list
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load routes."
        }), 500


# 5b. Delete a route
@admin_bp.route("/delete-route/<route_id>", methods=["DELETE"])
def delete_route(route_id):

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        route_ref = db.reference(f"routes/{route_id}")
        if not route_ref.get():
            return jsonify({
                "status": "error",
                "message": "Route not found."
            }), 404

        route_ref.delete()

        # Clear route_id on buses and remove stops belonging to the deleted route
        buses = db.reference("buses").get() or {}
        for bus_id, bus in buses.items():
            if bus.get("route_id") == route_id:
                db.reference(f"buses/{bus_id}").update({"route_id": ""})

        stops = db.reference("stops").get() or {}
        for stop_id, stop in stops.items():
            if stop.get("route_id") == route_id:
                db.reference(f"stops/{stop_id}").delete()

        return jsonify({
            "status": "success",
            "message": "Route deleted successfully."
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to delete route."
        }), 500


# 5c. View all stops
@admin_bp.route("/stops", methods=["GET"])
def get_stops():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        stops = db.reference("stops").get() or {}
        routes = db.reference("routes").get() or {}

        stop_list = []
        for stop_id, stop in stops.items():
            stop_item = dict(stop)
            stop_item["id"] = stop_id
            stop_item["stop_id"] = stop_id
            route_id = stop_item.get("route_id", "")
            if not stop_item.get("route_name") and route_id in routes:
                stop_item["route_name"] = routes[route_id].get("route_name", route_id)
            stop_list.append(stop_item)

        stop_list.sort(key=lambda s: (s.get("route_id", ""), int(s.get("sequence_number", 0))))

        return jsonify({
            "status": "success",
            "stops": stop_list
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load stops."
        }), 500


# 5d. Add a new stop
@admin_bp.route("/add-stop", methods=["POST"])
def add_stop():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    data = request.get_json(silent=True) or {}

    route_id = data.get("route_id", "").strip()
    stop_name = data.get("stop_name", "").strip()
    location = data.get("location", "").strip()
    sequence_number = data.get("sequence_number")

    if not route_id or not stop_name or not location:
        return jsonify({
            "status": "error",
            "message": "Route, stop name, and location are required."
        }), 400

    try:
        sequence_number = int(sequence_number)
    except (TypeError, ValueError):
        return jsonify({
            "status": "error",
            "message": "Sequence number must be a valid integer."
        }), 400

    if sequence_number < 1:
        return jsonify({
            "status": "error",
            "message": "Sequence number must be at least 1."
        }), 400

    try:
        route = db.reference(f"routes/{route_id}").get()
        if not route:
            return jsonify({
                "status": "error",
                "message": "Selected route does not exist."
            }), 404

        stop_id = "STOP_" + uuid.uuid4().hex[:10]

        stop_data = {
            "id": stop_id,
            "stop_id": stop_id,
            "route_id": route_id,
            "route_name": route.get("route_name", route_id),
            "stop_name": stop_name,
            "location": location,
            "sequence_number": sequence_number
        }

        db.reference(f"stops/{stop_id}").set(stop_data)
        _sync_route_stops(route_id)

        return jsonify({
            "status": "success",
            "message": "Bus stop added successfully.",
            "stop": stop_data
        }), 201

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to add stop."
        }), 500


# 5e. Delete a stop
@admin_bp.route("/delete-stop/<stop_id>", methods=["DELETE"])
def delete_stop(stop_id):

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        stop_ref = db.reference(f"stops/{stop_id}")
        stop = stop_ref.get()
        if not stop:
            return jsonify({
                "status": "error",
                "message": "Stop not found."
            }), 404

        route_id = stop.get("route_id")
        stop_ref.delete()
        if route_id:
            _sync_route_stops(route_id)

        return jsonify({
            "status": "success",
            "message": "Bus stop deleted successfully."
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to delete stop."
        }), 500


# 6. Register a conductor
@admin_bp.route("/add-conductor", methods=["POST"])
def add_conductor():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "status": "error",
            "message": "All fields are required."
        }), 400

    if len(password) < 8:
        return jsonify({
            "status": "error",
            "message": "Password must contain at least 8 characters."
        }), 400

    try:
        users_ref = db.reference("users")
        users = users_ref.get() or {}

        for user in users.values():
            if user.get("email") == email:
                return jsonify({
                    "status": "error",
                    "message": "Email already registered."
                }), 409

        conductor_id = "CONDUCTOR_" + uuid.uuid4().hex[:10]

        conductor_data = {
            "user_id": conductor_id,
            "name": name,
            "email": email,
            "password": generate_password_hash(password),
            "role": "conductor",
            "active": True,
            "assigned_bus": None
        }

        users_ref.child(conductor_id).set(conductor_data)

        return jsonify({
            "status": "success",
            "message": "Conductor registered successfully.",
            "conductor_id": conductor_id
        }), 201

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to register conductor."
        }), 500


# 7. Assign bus to conductor
@admin_bp.route("/assign-bus", methods=["POST"])
def assign_bus():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    data = request.get_json(silent=True) or {}

    conductor_id = data.get("conductor_id", "").strip()
    bus_id = data.get("bus_id", "").strip()

    if not conductor_id or not bus_id:
        return jsonify({
            "status": "error",
            "message": "Conductor ID and bus ID are required."
        }), 400

    try:
        conductor_ref = db.reference(f"users/{conductor_id}")

        bus_ref = db.reference(f"buses/{bus_id}")
        conductor = conductor_ref.get()
        bus = bus_ref.get()

        if not conductor or conductor.get("role") != "conductor":
            return jsonify({
                "status": "error",
                "message": "Invalid conductor."
            }), 404

        if not bus:
            return jsonify({
                "status": "error",
                "message": "Bus not found."
            }), 404

        # Unassign this bus from any other conductor
        users = db.reference("users").get() or {}
        for uid, u in users.items():
            if uid != conductor_id and u.get("assigned_bus") == bus_id:
                db.reference(f"users/{uid}").update({"assigned_bus": None})

        conductor_ref.update({
            "assigned_bus": bus_id
        })
        bus_ref.update({
            "assigned_conductor": conductor_id
        })

        return jsonify({
            "status": "success",
            "message": "Bus assigned successfully."
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to assign bus."
        }), 500


# 8. View all users
@admin_bp.route("/users", methods=["GET"])
def get_users():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    try:
        users = db.reference("users").get() or {}

        user_list = []
        for user_id, user in users.items():
            is_active = bool(user.get("active", True))
            user_list.append({
                "id": user_id,
                "user_id": user_id,
                "name": user.get("name", ""),
                "email": user.get("email", ""),
                "phone": user.get("phone", "-"),
                "role": user.get("role", "passenger"),
                "is_active": is_active,
                "active": is_active
            })

        return jsonify({
            "status": "success",
            "users": user_list
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to load users."
        }), 500


# 9. Activate or deactivate a user
@admin_bp.route("/user-status", methods=["POST"])
def change_user_status():

    if not admin_required():
        return jsonify({
            "status": "error",
            "message": "Admin access required."
        }), 401

    data = request.get_json(silent=True) or {}

    user_id = data.get("user_id", "").strip()
    active = data.get("is_active") if "is_active" in data else data.get("active")

    if not user_id or not isinstance(active, bool):
        return jsonify({
            "status": "error",
            "message": "Valid user ID and active status are required."
        }), 400

    if user_id == session["user_id"]:
        return jsonify({
            "status": "error",
            "message": "You cannot deactivate your own account."
        }), 400

    try:
        user_ref = db.reference(f"users/{user_id}")
        user = user_ref.get()

        if not user:
            return jsonify({
                "status": "error",
                "message": "User not found."
            }), 404

        user_ref.update({
            "active": active
        })

        return jsonify({
            "status": "success",
            "message": "User status updated successfully."
        })

    except Exception:
        return jsonify({
            "status": "error",
            "message": "Unable to update user status."
        }), 500
