from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import date, datetime ,timedelta
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import os
import secrets

app = Flask(__name__)
app.config['SECRET_KEY'] = secrets.token_hex(16)

bcrypt = Bcrypt(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
class User(UserMixin):
    def __init__(self, user_id, name, email, password_hash):
        self.id = str(user_id)
        self.name = name
        self.email = email
        self.password_hash = password_hash


@login_manager.user_loader
def load_user(user_id):
    conn = get_db_connection()

    user = conn.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    ).fetchone()

    conn.close()

    if user:
        return User(
            user["id"],
            user["name"],
            user["email"],
            user["password_hash"]
        )

    return None
CORS(app, origins=["http://localhost:3000"])

DATABASE = "aquasave.db"


# Connect to database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def init_db():
    conn = get_db_connection()

    # Create users table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)

    # Keep existing water_usage table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS water_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity TEXT NOT NULL,
            litres REAL NOT NULL CHECK(litres > 0),
            entry_date TEXT NOT NULL
        )
    """)

    # Add user_id to existing table if it doesn't exist
    columns = [
        row["name"]
        for row in conn.execute(
            "PRAGMA table_info(water_usage)"
        ).fetchall()
    ]

    if "user_id" not in columns:
        conn.execute("""
            ALTER TABLE water_usage
            ADD COLUMN user_id INTEGER REFERENCES users(id)
        """)

    conn.commit()
    conn.close()

    print("AquaSave database initialized successfully!")


# Homepage
@app.route("/")
def home():
    return jsonify({
        "project": "AquaSave",
        "message": "Backend is running!"
    })


# Backend health check
@app.route("/api/health")
def health():
    return jsonify({
        "status": "success",
        "message": "Backend connection successful"
    })


# API 1: Add water usage
@app.route("/api/add-usage", methods=["POST"])
def add_usage():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Please send valid JSON"}), 400

    activity = data.get("activity")
    litres = data.get("litres")
    entry_date = data.get("entry_date", date.today().isoformat())

    if not isinstance(activity, str) or not activity.strip():
        return jsonify({"error": "Activity is required"}), 400

    if isinstance(litres, bool) or not isinstance(litres, (int, float)) or litres <= 0:
        return jsonify({"error": "Litres must be a positive number"}), 400

    try:
        datetime.strptime(entry_date, "%Y-%m-%d")
    except (ValueError, TypeError):
        return jsonify({"error": "Date must use YYYY-MM-DD format"}), 400

    conn = get_db_connection()

    cursor = conn.execute("""
        INSERT INTO water_usage (activity, litres, entry_date)
        VALUES (?, ?, ?)
    """, (activity.strip(), litres, entry_date))

    conn.commit()
    record_id = cursor.lastrowid
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Water usage saved successfully!",
        "record_id": record_id
    }), 201


# API 2: Retrieve water usage
@app.route("/api/usage", methods=["GET"])
def get_usage():

    conn = get_db_connection()

    records = conn.execute("""
        SELECT * FROM water_usage
        ORDER BY entry_date DESC, id DESC
    """).fetchall()

    conn.close()

    return jsonify({
        "status": "success",
        "total_records": len(records),
        "records": [dict(record) for record in records]
    })


# API 3: Water usage summary
@app.route("/api/summary", methods=["GET"])
def get_summary():

    today = date.today()
    week_start = today - timedelta(days=6)

    conn = get_db_connection()

    # Today's total
    daily_total = conn.execute("""
        SELECT COALESCE(SUM(litres), 0)
        FROM water_usage
        WHERE entry_date = ?
    """, (today.isoformat(),)).fetchone()[0]

    # Last 7 days' total
    weekly_total = conn.execute("""
        SELECT COALESCE(SUM(litres), 0)
        FROM water_usage
        WHERE entry_date BETWEEN ? AND ?
    """, (week_start.isoformat(), today.isoformat())).fetchone()[0]

    # Activity-wise breakdown for the last 7 days
    activity_data = conn.execute("""
        SELECT activity, SUM(litres) AS total_litres
        FROM water_usage
        WHERE entry_date BETWEEN ? AND ?
        GROUP BY activity
    """, (week_start.isoformat(), today.isoformat())).fetchall()

    conn.close()

    return jsonify({
        "status": "success",
        "daily_total": daily_total,
        "weekly_total": weekly_total,
        "activity_breakdown": [
            dict(row) for row in activity_data
        ]
    })
@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    confirm = data.get("confirm")

    if not all(
        isinstance(value, str) and value.strip()
        for value in [name, email, password, confirm]
    ):
        return jsonify({"error": "All fields are required"}), 400

    name = name.strip()
    email = email.strip().lower()

    if "@" not in email or "." not in email:
        return jsonify({"error": "Enter a valid email"}), 400

    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    if password != confirm:
        return jsonify({"error": "Passwords do not match"}), 400

    conn = get_db_connection()

    existing = conn.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    if existing:
        conn.close()
        return jsonify({"error": "Email already registered"}), 409

    password_hash = bcrypt.generate_password_hash(
        password
    ).decode("utf-8")

    conn.execute("""
        INSERT INTO users (name, email, password_hash)
        VALUES (?, ?, ?)
    """, (name, email, password_hash))

    conn.commit()
    conn.close()

    return jsonify({
        "status": "success",
        "message": "Account created successfully!"
    }), 201
@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid request"}), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({"error": "Email and password are required"}), 400

    email = email.strip().lower()

    conn = get_db_connection()

    user_data = conn.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()

    conn.close()

    if not user_data or not bcrypt.check_password_hash(
        user_data["password_hash"], password
    ):
        return jsonify({"error": "Invalid email or password"}), 401

    user = User(
        user_data["id"],
        user_data["name"],
        user_data["email"],
        user_data["password_hash"]
    )

    login_user(user)

    return jsonify({
        "status": "success",
        "message": "Login successful!",
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    })
@app.route("/api/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    return jsonify({
        "status": "success",
        "message": "Logged out successfully"
    })


@app.route("/api/profile", methods=["GET"])
@login_required
def profile():

    return jsonify({
        "status": "success",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email
        }
    })
if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)