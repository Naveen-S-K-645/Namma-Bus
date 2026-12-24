import json
import os
import threading
import uuid

from dotenv import load_dotenv

try:
    import firebase_admin
    from firebase_admin import credentials, db as firebase_db
except ImportError:
    firebase_admin = None
    credentials = None
    firebase_db = None


# Locate the backend folder
BACKEND_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Load environment variables from backend/.env
load_dotenv(os.path.join(BACKEND_DIR, ".env"))

LOCAL_DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "local_db.json"
)

_LOCAL_DB_LOCK = threading.RLock()
_USE_FIREBASE = False


class _LocalPushResult:
    """Mimic Firebase push() return object with a .key attribute."""

    def __init__(self, key):
        self.key = key


class LocalReference:
    """File-backed local JSON implementation of firebase_admin.db.Reference."""

    def __init__(self, path="/", db_path=LOCAL_DB_PATH):
        self.db_path = db_path
        cleaned = (path or "/").strip("/")
        self.parts = [p for p in cleaned.split("/") if p]

    def _read_root(self):
        if not os.path.isfile(self.db_path):
            return {}
        with open(self.db_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            return json.loads(content) if content else {}

    def _write_root(self, data):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    def _get_node(self, root):
        node = root
        for part in self.parts:
            if not isinstance(node, dict) or part not in node:
                return None
            node = node[part]
        return node

    def _ensure_parent(self, root):
        node = root
        for part in self.parts[:-1]:
            if part not in node or not isinstance(node[part], dict):
                node[part] = {}
            node = node[part]
        return node

    def child(self, subpath):
        sub = (subpath or "").strip("/")
        combined = "/".join(self.parts + ([p for p in sub.split("/") if p] if sub else []))
        return LocalReference(combined, self.db_path)

    def get(self):
        with _LOCAL_DB_LOCK:
            root = self._read_root()
            node = self._get_node(root)
            if isinstance(node, (dict, list)):
                return json.loads(json.dumps(node))
            return node

    def set(self, value):
        with _LOCAL_DB_LOCK:
            root = self._read_root()
            if not self.parts:
                if not isinstance(value, dict):
                    raise ValueError("Root value must be a dictionary.")
                self._write_root(value)
                return
            parent = self._ensure_parent(root)
            parent[self.parts[-1]] = value
            self._write_root(root)

    def update(self, value):
        if not isinstance(value, dict):
            raise ValueError("Update value must be a dictionary.")
        with _LOCAL_DB_LOCK:
            root = self._read_root()
            if not self.parts:
                root.update(value)
                self._write_root(root)
                return
            parent = self._ensure_parent(root)
            key = self.parts[-1]
            existing = parent.get(key)
            if not isinstance(existing, dict):
                existing = {}
            existing.update(value)
            parent[key] = existing
            self._write_root(root)

    def push(self, value):
        key = "-" + uuid.uuid4().hex[:19]
        self.child(key).set(value)
        return _LocalPushResult(key)

    def delete(self):
        with _LOCAL_DB_LOCK:
            if not self.parts:
                self._write_root({})
                return
            root = self._read_root()
            node = root
            for part in self.parts[:-1]:
                if not isinstance(node, dict) or part not in node:
                    return
                node = node[part]
            if isinstance(node, dict):
                node.pop(self.parts[-1], None)
                self._write_root(root)


class DatabaseProxy:
    """Unified db proxy exposing .reference(path) for Firebase or Local DB."""

    def reference(self, path="/"):
        return get_database_reference(path)


db = DatabaseProxy()


def _firebase_configured():
    if firebase_admin is None:
        return False

    database_url = os.getenv("FIREBASE_DATABASE_URL", "").strip()
    if not database_url or "YOUR-PROJECT-ID" in database_url:
        return False

    credentials_path = os.getenv("FIREBASE_CREDENTIALS", "serviceAccountKey.json")
    if not os.path.isabs(credentials_path):
        credentials_path = os.path.join(BACKEND_DIR, credentials_path)

    return os.path.isfile(credentials_path)


def initialize_firebase():
    """Initialize Firebase if configured, otherwise initialize local JSON database."""
    global _USE_FIREBASE

    if _firebase_configured():
        try:
            firebase_app = firebase_admin.get_app()
        except ValueError:
            database_url = os.getenv("FIREBASE_DATABASE_URL").strip()
            credentials_path = os.getenv("FIREBASE_CREDENTIALS", "serviceAccountKey.json")
            if not os.path.isabs(credentials_path):
                credentials_path = os.path.join(BACKEND_DIR, credentials_path)
            credential = credentials.Certificate(credentials_path)
            firebase_app = firebase_admin.initialize_app(
                credential,
                {"databaseURL": database_url}
            )
        _USE_FIREBASE = True
        return firebase_db.reference("/", app=firebase_app)

    _USE_FIREBASE = False
    if not os.path.isfile(LOCAL_DB_PATH):
        LocalReference("/", LOCAL_DB_PATH).set({
            "users": {},
            "routes": {},
            "stops": {},
            "buses": {},
            "bus_updates": {},
            "notifications": {}
        })
    return LocalReference("/", LOCAL_DB_PATH)


def is_firebase_connected():
    """Return True if Firebase is active, False if using local JSON DB."""
    return _USE_FIREBASE


def get_database_reference(path="/"):
    """Return a reference to a Firebase or local JSON database path."""
    if _USE_FIREBASE and firebase_admin is not None:
        firebase_app = firebase_admin.get_app()
        return firebase_db.reference(path, app=firebase_app)
    return LocalReference(path, LOCAL_DB_PATH)
