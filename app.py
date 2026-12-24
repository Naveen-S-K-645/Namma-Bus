import os

from flask import Flask, jsonify, send_from_directory, session
from flask_cors import CORS

from config import SECRET_KEY, DEBUG, initialize_firebase
from database.firebase_config import is_firebase_connected

# Import application modules
from routes.auth import auth_bp
from routes.passenger import passenger_bp
from routes.conductor import conductor_bp
from routes.admin import admin_bp

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "Frontend"))

app = Flask(__name__, static_folder=None)

# Flask configuration
app.config["SECRET_KEY"] = SECRET_KEY
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# Enable frontend API requests with session cookies
CORS(app, supports_credentials=True)

# Connect Firebase or local database
try:
    database = initialize_firebase()
    if is_firebase_connected():
        print("NAMMA BUS Firebase connected successfully!")
    else:
        print("NAMMA BUS Local JSON database connected successfully!")
except Exception as error:
    database = None
    print("Database connection error:", error)


# Register API modules
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(passenger_bp, url_prefix="/api/passenger")
app.register_blueprint(conductor_bp, url_prefix="/api/conductor")
app.register_blueprint(admin_bp, url_prefix="/api/admin")


# Alias /api/logout for admin frontend scripts
@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({
        "status": "success",
        "message": "Logged out successfully."
    })


# API root info
@app.route("/api")
def api_info():
    return jsonify({
        "project": "NAMMA BUS",
        "message": "Smart Bus Tracking System",
        "status": "Server is running"
    })


# Health check
@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "database_connected": database is not None,
        "firebase_connected": is_firebase_connected()
    })


# Serve Frontend pages and assets
@app.route("/")
def serve_index():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.route("/<path:filename>")
def serve_frontend(filename):
    if filename.startswith("api/"):
        return jsonify({
            "status": "error",
            "message": "API endpoint not found"
        }), 404

    file_path = os.path.join(FRONTEND_DIR, filename)
    if os.path.isfile(file_path):
        return send_from_directory(FRONTEND_DIR, filename)

    return jsonify({
        "status": "error",
        "message": "Page or endpoint not found"
    }), 404


# Error handler
@app.errorhandler(404)
def page_not_found(error):
    return jsonify({
        "status": "error",
        "message": "API endpoint not found"
    }), 404


# Start server
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=DEBUG
    )
