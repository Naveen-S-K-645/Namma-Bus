
import getpass

from werkzeug.security import generate_password_hash

from database.firebase_config import initialize_firebase, db


def create_admin():

    # Initialize Firebase
    initialize_firebase()

    print("\n================================")
    print("      NAMMA BUS ADMIN SETUP")
    print("================================\n")

    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()

    password = getpass.getpass("Create admin password: ")
    confirm_password = getpass.getpass("Confirm password: ")

    if not name or not email or not password:
        print("Error: All fields are required.")
        return

    if "@" not in email or "." not in email.split("@")[-1]:
        print("Error: Enter a valid email address.")
        return

    if len(password) < 8:
        print("Error: Password must contain at least 8 characters.")
        return

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    users_ref = db.reference("users")
    users = users_ref.get() or {}

    # Check for an existing admin account
    for user in users.values():
        if user.get("email", "").lower() == email:
            print("Error: This email is already registered.")
            return

    admin_data = {
        "name": name,
        "email": email,
        "password": generate_password_hash(password),
        "role": "admin",
        "active": True
    }

    new_admin = users_ref.push(admin_data)

    print("\nAdmin account created successfully!")
    print("Admin ID:", new_admin.key)
    print("You can now log in using your admin credentials.")


if __name__ == "__main__":
    create_admin()
