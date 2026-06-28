from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_from_directory
from database import init_db, get_db
import hashlib
import os
from datetime import datetime

app = Flask(__name__, static_folder="static", static_url_path="/static")
app.secret_key = "evacuai-secret-2024"

# Explicit route so map.svg is always served with the correct MIME type
@app.route("/static/map.svg")
def serve_map():
    return send_from_directory(app.static_folder, "map.svg", mimetype="image/svg+xml")

init_db()

# ── helpers ──────────────────────────────────────────────────────────────────

def hash_pw(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

def current_user():
    return session.get("user")

# ── pages ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    if current_user():
        role = session.get("role")
        return redirect(url_for("admin_page") if role == "admin" else url_for("student_page"))
    return render_template("index.html")

@app.route("/student")
def student_page():
    if not current_user() or session.get("role") != "student":
        return redirect(url_for("index"))
    return render_template("student.html", name=session.get("name"))

@app.route("/admin")
def admin_page():
    if not current_user() or session.get("role") != "admin":
        return redirect(url_for("index"))
    return render_template("admin.html", name=session.get("name"))

# ── auth API ─────────────────────────────────────────────────────────────────

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    name  = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    pw    = data.get("password", "")
    role  = data.get("role", "student")

    if not name or not email or not pw:
        return jsonify({"error": "All fields are required."}), 400
    if role not in ("student", "admin"):
        return jsonify({"error": "Invalid role."}), 400

    db = get_db()
    existing = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
    if existing:
        return jsonify({"error": "Email already registered."}), 409

    db.execute(
        "INSERT INTO users (name, email, password, role) VALUES (?,?,?,?)",
        (name, email, hash_pw(pw), role)
    )
    db.commit()
    return jsonify({"message": "Account created. Please log in."})

@app.route("/api/login", methods=["POST"])
def login():
    data  = request.get_json()
    email = data.get("email", "").strip().lower()
    pw    = data.get("password", "")

    db   = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, hash_pw(pw))
    ).fetchone()

    if not user:
        return jsonify({"error": "Incorrect email or password."}), 401

    session["user"] = user["id"]
    session["name"] = user["name"]
    session["role"] = user["role"]
    return jsonify({"role": user["role"], "name": user["name"]})

@app.route("/api/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out."})

# ── alerts API ────────────────────────────────────────────────────────────────

@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    db = get_db()
    rows = db.execute(
        "SELECT * FROM alerts ORDER BY created_at DESC LIMIT 20"
    ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/alerts", methods=["POST"])
def post_alert():
    if not current_user():
        return jsonify({"error": "Unauthorized"}), 401
    data     = request.get_json()
    kind     = data.get("type", "general")
    message  = data.get("message", "").strip()
    sender   = data.get("sender", session.get("name", "Unknown"))
    role     = session.get("role", "student")

    if not message:
        return jsonify({"error": "Message cannot be empty."}), 400

    db = get_db()
    db.execute(
        "INSERT INTO alerts (type, message, sender, sender_role, created_at) VALUES (?,?,?,?,?)",
        (kind, message, sender, role, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    db.commit()
    return jsonify({"message": "Alert sent."})

# ── reports API ───────────────────────────────────────────────────────────────

@app.route("/api/reports", methods=["GET"])
def get_reports():
    if not current_user() or session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    db   = get_db()
    rows = db.execute(
        "SELECT r.*, u.name as student_name FROM reports r JOIN users u ON r.user_id=u.id ORDER BY r.created_at DESC"
    ).fetchall()
    return jsonify([dict(r) for r in rows])

@app.route("/api/reports", methods=["POST"])
def post_report():
    if not current_user():
        return jsonify({"error": "Unauthorized"}), 401
    data     = request.get_json()
    location = data.get("location", "").strip()
    detail   = data.get("detail", "").strip()
    if not location:
        return jsonify({"error": "Location is required."}), 400
    db = get_db()
    db.execute(
        "INSERT INTO reports (user_id, location, detail, created_at) VALUES (?,?,?,?)",
        (current_user(), location, detail, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    db.commit()
    return jsonify({"message": "Report submitted."})

# ── safety API ────────────────────────────────────────────────────────────────

@app.route("/api/safe", methods=["POST"])
def mark_safe():
    if not current_user():
        return jsonify({"error": "Unauthorized"}), 401
    db = get_db()
    db.execute(
        "INSERT OR REPLACE INTO safety_status (user_id, is_safe, updated_at) VALUES (?,1,?)",
        (current_user(), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    db.commit()
    return jsonify({"message": "You have been marked as safe."})

@app.route("/api/safety", methods=["GET"])
def get_safety():
    if not current_user() or session.get("role") != "admin":
        return jsonify({"error": "Unauthorized"}), 401
    db   = get_db()
    rows = db.execute(
        "SELECT u.name, u.email, COALESCE(s.is_safe,0) as is_safe, s.updated_at "
        "FROM users u LEFT JOIN safety_status s ON u.id=s.user_id WHERE u.role='student'"
    ).fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    app.run(debug=True, port=5000)
