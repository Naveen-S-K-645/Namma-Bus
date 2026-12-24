
from database.firebase_config import db
from datetime import datetime, timezone


def get_all_routes():
    """Get all routes from Firebase."""

    routes = db.reference("routes").get() or {}

    result = []

    for route_id, route_data in routes.items():
        route_data["route_id"] = route_id
        result.append(route_data)

    return result


def get_route_by_id(route_id):
    """Get a particular route."""

    route = db.reference(
        f"routes/{route_id}"
    ).get()

    if not route:
        return None

    route["route_id"] = route_id
    return route


def add_route(route_name, stops):
    """Create a new bus route."""

    route_name = route_name.strip()

    if not route_name:
        raise ValueError("Route name is required.")

    if not isinstance(stops, list) or len(stops) < 2:
        raise ValueError("A route must have at least two stops.")

    clean_stops = []

    for stop in stops:
        if not isinstance(stop, str) or not stop.strip():
            raise ValueError("Stop names cannot be empty.")

        clean_stops.append(stop.strip())

    if len({stop.lower() for stop in clean_stops}) != len(clean_stops):
        raise ValueError("Duplicate stops are not allowed.")

    route_data = {
        "route_name": route_name,
        "stops": clean_stops,
        "active": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    new_route = db.reference("routes").push(route_data)

    return {
        "route_id": new_route.key,
        **route_data
    }


def update_route(route_id, updated_data):
    """Update route information."""

    route_ref = db.reference(f"routes/{route_id}")

    existing_route = route_ref.get()

    if not existing_route:
        raise ValueError("Route not found.")

    clean_data = {}

    if "route_name" in updated_data:
        route_name = updated_data["route_name"]

        if not isinstance(route_name, str) or not route_name.strip():
            raise ValueError("Invalid route name.")

        clean_data["route_name"] = route_name.strip()

    if "stops" in updated_data:
        stops = updated_data["stops"]

        if not isinstance(stops, list) or len(stops) < 2:
            raise ValueError("At least two stops are required.")

        clean_stops = []

        for stop in stops:
            if not isinstance(stop, str) or not stop.strip():
                raise ValueError("Invalid stop name.")

            clean_stops.append(stop.strip())

        if len({stop.lower() for stop in clean_stops}) != len(clean_stops):
            raise ValueError("Duplicate stops are not allowed.")

        clean_data["stops"] = clean_stops

    if not clean_data:
        raise ValueError("No valid route details provided.")

    route_ref.update(clean_data)

    return get_route_by_id(route_id)


def delete_route(route_id):
    """Deactivate a route instead of permanently deleting it."""

    route_ref = db.reference(f"routes/{route_id}")

    if not route_ref.get():
        raise ValueError("Route not found.")

    route_ref.update({
        "active": False
    })

    return True
