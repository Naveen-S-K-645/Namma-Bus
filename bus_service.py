
from database.firebase_config import db
from datetime import datetime, timezone


def get_all_buses():
    """Retrieve all buses from Firebase."""

    buses = db.reference("buses").get() or {}

    result = []

    for bus_id, bus_data in buses.items():
        bus_data["bus_id"] = bus_id
        result.append(bus_data)

    return result


def get_bus_by_id(bus_id):
    """Retrieve one bus using its ID."""

    bus_data = db.reference(f"buses/{bus_id}").get()

    if not bus_data:
        return None

    bus_data["bus_id"] = bus_id
    return bus_data


def add_bus(bus_number, bus_name, route_id):
    """Add a new bus to Firebase."""

    bus_number = bus_number.strip()
    bus_name = bus_name.strip()
    route_id = route_id.strip()

    if not bus_number or not bus_name or not route_id:
        raise ValueError("All bus details are required.")

    route = db.reference(f"routes/{route_id}").get()

    if not route:
        raise ValueError("Selected route does not exist.")

    existing_buses = get_all_buses()

    for bus in existing_buses:
        if bus.get("bus_number", "").lower() == bus_number.lower():
            raise ValueError("This bus number already exists.")

    bus_data = {
        "bus_number": bus_number,
        "bus_name": bus_name,
        "route_id": route_id,
        "active": True,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    new_bus = db.reference("buses").push(bus_data)

    return {
        "bus_id": new_bus.key,
        **bus_data
    }


def update_bus(bus_id, updated_data):
    """Update bus details."""

    bus_ref = db.reference(f"buses/{bus_id}")

    existing_bus = bus_ref.get()

    if not existing_bus:
        raise ValueError("Bus not found.")

    allowed_fields = [
        "bus_number",
        "bus_name",
        "route_id",
        "active"
    ]

    clean_data = {}

    for field in allowed_fields:
        if field in updated_data:
            clean_data[field] = updated_data[field]

    if "route_id" in clean_data:
        route = db.reference(
            f"routes/{clean_data['route_id']}"
        ).get()

        if not route:
            raise ValueError("Selected route does not exist.")

    if "bus_number" in clean_data:
        new_number = str(clean_data["bus_number"]).strip()

        if not new_number:
            raise ValueError("Bus number cannot be empty.")

        for bus in get_all_buses():
            if (
                bus["bus_id"] != bus_id
                and bus.get("bus_number", "").lower()
                == new_number.lower()
            ):
                raise ValueError("Bus number already exists.")

        clean_data["bus_number"] = new_number

    if "bus_name" in clean_data:
        clean_data["bus_name"] = str(
            clean_data["bus_name"]
        ).strip()

    if not clean_data:
        raise ValueError("No valid fields provided.")

    bus_ref.update(clean_data)

    return get_bus_by_id(bus_id)


def delete_bus(bus_id):
    """Permanently delete a bus."""

    bus_ref = db.reference(f"buses/{bus_id}")

    if not bus_ref.get():
        raise ValueError("Bus not found.")

    bus_ref.delete()

    return True
