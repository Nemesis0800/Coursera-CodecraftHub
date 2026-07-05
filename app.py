"""
CodeCraftHub - A simple REST API for tracking courses you want to learn.

This app stores all data in a local JSON file (courses.json) instead of a
database. It's built with Flask and covers the four basic CRUD operations:
Create, Read, Update, and Delete.
"""

import json
import os
from datetime import datetime

from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# The JSON file lives right next to this script, so the app works no matter
# which directory you run it from.
COURSES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "courses.json")

# The only status values we consider valid. Anything else is rejected.
VALID_STATUSES = ["Not Started", "In Progress", "Completed"]

# Fields that must be present in every course a user creates.
REQUIRED_FIELDS = ["name", "description", "target_date", "status"]


# ---------------------------------------------------------------------------
# Storage helpers (read/write courses.json)
# ---------------------------------------------------------------------------

def init_courses_file():
    """Create courses.json with an empty list if it doesn't exist yet.

    This runs once when the app starts, so the very first request always
    has a valid file to work with.
    """
    if not os.path.exists(COURSES_FILE):
        save_courses([])


def load_courses():
    """Read all courses from courses.json and return them as a list.

    Raises a RuntimeError with a friendly message if the file is missing,
    unreadable, or contains invalid JSON. Routes catch this and turn it
    into a proper 500 response instead of crashing the app.
    """
    try:
        with open(COURSES_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        # Shouldn't normally happen because init_courses_file() runs at
        # startup, but we handle it defensively anyway.
        return []
    except json.JSONDecodeError:
        raise RuntimeError("courses.json contains invalid JSON and could not be read.")
    except OSError as e:
        raise RuntimeError(f"Could not read courses.json: {e}")


def save_courses(courses):
    """Write the given list of courses to courses.json.

    Raises a RuntimeError if the file can't be written (e.g. permissions
    issue, disk full, etc.).
    """
    try:
        with open(COURSES_FILE, "w") as f:
            json.dump(courses, f, indent=2)
    except OSError as e:
        raise RuntimeError(f"Could not write to courses.json: {e}")


def get_next_id(courses):
    """Work out the next auto-incrementing id (starts at 1)."""
    if not courses:
        return 1
    return max(course["id"] for course in courses) + 1


def find_course(courses, course_id):
    """Return the course with the given id, or None if it doesn't exist."""
    for course in courses:
        if course["id"] == course_id:
            return course
    return None


# ---------------------------------------------------------------------------
# Validation helpers
# ---------------------------------------------------------------------------

def validate_date_format(date_string):
    """Check that date_string matches YYYY-MM-DD. Returns True/False."""
    try:
        datetime.strptime(date_string, "%Y-%m-%d")
        return True
    except (ValueError, TypeError):
        return False


def validate_course_data(data, required=True):
    """Validate incoming course data (for both create and update).

    - required=True: all fields in REQUIRED_FIELDS must be present
      (used for POST, where the client must submit a complete course).
    - required=False: fields are optional, but if present, they must be
      valid (used for PUT, where the client may update only some fields).

    Returns a list of error messages. An empty list means the data is valid.
    """
    errors = []

    if not isinstance(data, dict):
        return ["Request body must be a JSON object."]

    if required:
        missing = [field for field in REQUIRED_FIELDS if field not in data or data[field] in (None, "")]
        if missing:
            errors.append(f"Missing required field(s): {', '.join(missing)}")

    # Only validate fields that were actually provided.
    if "name" in data and not str(data["name"]).strip():
        errors.append("Field 'name' cannot be empty.")

    if "description" in data and not str(data["description"]).strip():
        errors.append("Field 'description' cannot be empty.")

    if "target_date" in data and data["target_date"] not in (None, ""):
        if not validate_date_format(data["target_date"]):
            errors.append("Field 'target_date' must be in YYYY-MM-DD format.")

    if "status" in data and data["status"] not in (None, ""):
        if data["status"] not in VALID_STATUSES:
            errors.append(f"Field 'status' must be one of: {', '.join(VALID_STATUSES)}")

    return errors


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/api/courses", methods=["POST"])
def create_course():
    """Add a new course."""
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    errors = validate_course_data(data, required=True)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    try:
        courses = load_courses()

        new_course = {
            "id": get_next_id(courses),
            "name": data["name"].strip(),
            "description": data["description"].strip(),
            "target_date": data["target_date"],
            "status": data["status"],
            "created_at": datetime.utcnow().isoformat() + "Z",
        }

        courses.append(new_course)
        save_courses(courses)

        return jsonify(new_course), 201

    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/courses", methods=["GET"])
def get_courses():
    """Get all courses."""
    try:
        courses = load_courses()
        return jsonify(courses), 200
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/courses/<int:course_id>", methods=["GET"])
def get_course(course_id):
    """Get a single course by id."""
    try:
        courses = load_courses()
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    course = find_course(courses, course_id)
    if course is None:
        return jsonify({"error": f"Course with id {course_id} not found."}), 404

    return jsonify(course), 200


@app.route("/api/courses/<int:course_id>", methods=["PUT"])
def update_course(course_id):
    """Update an existing course. Any subset of fields may be provided."""
    data = request.get_json(silent=True)

    if data is None:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    errors = validate_course_data(data, required=False)
    if errors:
        return jsonify({"error": "Validation failed", "details": errors}), 400

    try:
        courses = load_courses()
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    course = find_course(courses, course_id)
    if course is None:
        return jsonify({"error": f"Course with id {course_id} not found."}), 404

    # Only overwrite fields the client actually sent.
    for field in ("name", "description", "target_date", "status"):
        if field in data:
            value = data[field]
            course[field] = value.strip() if isinstance(value, str) else value

    try:
        save_courses(courses)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    return jsonify(course), 200


@app.route("/api/courses/<int:course_id>", methods=["DELETE"])
def delete_course(course_id):
    """Delete a course by id."""
    try:
        courses = load_courses()
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    course = find_course(courses, course_id)
    if course is None:
        return jsonify({"error": f"Course with id {course_id} not found."}), 404

    courses = [c for c in courses if c["id"] != course_id]

    try:
        save_courses(courses)
    except RuntimeError as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({"message": f"Course with id {course_id} deleted."}), 200


# ---------------------------------------------------------------------------
# Generic error handlers (catch things Flask itself raises)
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def handle_404(e):
    return jsonify({"error": "The requested endpoint does not exist."}), 404


@app.errorhandler(405)
def handle_405(e):
    return jsonify({"error": "This HTTP method is not allowed for this endpoint."}), 405


@app.errorhandler(500)
def handle_500(e):
    return jsonify({"error": "An unexpected server error occurred."}), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_courses_file()
    print("CodeCraftHub API is starting...")
    print(f"Data will be stored in: {COURSES_FILE}")
    print("API will be available at: http://localhost:5000")
    app.run(debug=True)