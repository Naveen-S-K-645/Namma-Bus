
from database.firebase_config import get_database_reference


def get_data(path):
    """Read data from a Firebase database path."""

    reference = get_database_reference(path)
    return reference.get()


def add_data(path, data):
    """Add a new record with an automatically generated ID."""

    if not isinstance(data, dict) or not data:
        raise ValueError("Data must be a non-empty dictionary.")

    reference = get_database_reference(path)
    new_record = reference.push(data)

    return new_record.key


def set_data(path, data):
    """Create or replace data at a specific path."""

    reference = get_database_reference(path)
    reference.set(data)

    return True


def update_data(path, data):
    """Update selected fields without replacing the entire record."""

    if not isinstance(data, dict) or not data:
        raise ValueError("Update data must be a non-empty dictionary.")

    reference = get_database_reference(path)

    if reference.get() is None:
        raise ValueError("Record not found.")

    reference.update(data)

    return True


def delete_data(path):
    """Permanently delete a record at a specific path."""

    if not path or not path.strip("/"):
        raise ValueError("Cannot delete the database root.")

    reference = get_database_reference(path)

    if reference.get() is None:
        raise ValueError("Record not found.")

    reference.delete()

    return True


def record_exists(path):
    """Check whether a record exists."""

    reference = get_database_reference(path)
    return reference.get() is not None


def get_all_records(path):
    """Return records stored under a database collection."""

    records = get_data(path)

    if records is None:
        return {}

    if not isinstance(records, dict):
        raise ValueError("Expected a collection of records.")

    return records
