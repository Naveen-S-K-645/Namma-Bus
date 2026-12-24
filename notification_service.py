
from database.firebase_config import db
from datetime import datetime, timezone


def create_notification(user_id, title, message, notification_type="general"):
    """Create a notification for a passenger."""

    if not user_id or not title or not message:
        raise ValueError("User ID, title and message are required.")

    notification_data = {
        "title": title,
        "message": message,
        "type": notification_type,
        "read": False,
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    notification_ref = db.reference(
        f"notifications/{user_id}"
    ).push(notification_data)

    return {
        "notification_id": notification_ref.key,
        **notification_data
    }


def get_user_notifications(user_id):
    """Get all notifications for a user."""

    notifications = db.reference(
        f"notifications/{user_id}"
    ).get() or {}

    result = []

    for notification_id, notification_data in notifications.items():
        notification_data["notification_id"] = notification_id
        result.append(notification_data)

    result.reverse()

    return result


def mark_notification_as_read(user_id, notification_id):
    """Mark a notification as read."""

    notification_ref = db.reference(
        f"notifications/{user_id}/{notification_id}"
    )

    notification = notification_ref.get()

    if not notification:
        raise ValueError("Notification not found.")

    notification_ref.update({
        "read": True
    })

    return True


def notify_bus_delay(bus_id, delay_message):
    """Notify passengers who are registered for this bus."""

    passengers = db.reference(
        f"bus_passengers/{bus_id}"
    ).get() or {}

    sent_count = 0

    for user_id in passengers:
        create_notification(
            user_id,
            "Bus Delayed",
            delay_message,
            "delay"
        )
        sent_count += 1

    return sent_count


def notify_bus_reached_stop(bus_id, stop_name):
    """Notify passengers that the bus reached a stop."""

    passengers = db.reference(
        f"bus_passengers/{bus_id}"
    ).get() or {}

    sent_count = 0

    for user_id, passenger_data in passengers.items():

        destination = passenger_data.get("destination")

        if destination and destination.lower() == stop_name.lower():
            create_notification(
                user_id,
                "Bus Arrived",
                f"Your bus has reached {stop_name}.",
                "arrival"
            )
            sent_count += 1

    return sent_count
