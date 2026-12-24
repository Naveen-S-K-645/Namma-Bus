import os
from dotenv import load_dotenv

from database.firebase_config import initialize_firebase as _init_db

# Load environment variables
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
load_dotenv(os.path.join(BACKEND_DIR, ".env"))

# Flask configuration
SECRET_KEY = os.getenv("FLASK_SECRET_KEY") or "namma-bus-dev-secret-key"
DEBUG = os.getenv("FLASK_DEBUG", "False").lower() == "true"

# Firebase configuration
FIREBASE_DATABASE_URL = os.getenv("FIREBASE_DATABASE_URL")
FIREBASE_CREDENTIALS = os.getenv(
    "FIREBASE_CREDENTIALS",
    "serviceAccountKey.json"
)


def initialize_firebase():
    """Initialize Firebase or fall back to local JSON database."""
    return _init_db()
