"""
Laikipia Track — Rangeland Monitoring Platform
Sprint 1 MVP: Wildlife Monitoring, Grazing Mapping, Land Degradation
Reporting, and Livestock Tracking.

Run:
    pip install -r requirements.txt
    python app.py
Then open http://127.0.0.1:5000
"""

import os
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "laikipia.db")
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-key-change-me"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS wildlife_sightings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            species TEXT NOT NULL,
            count INTEGER NOT NULL DEFAULT 1,
            latitude REAL,
            longitude REAL,
            photo_filename TEXT,
            notes TEXT,
            recorded_by TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS grazing_zones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            capacity_livestock_units INTEGER,
            status TEXT NOT NULL DEFAULT 'Open',
            notes TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS degradation_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location TEXT NOT NULL,
            latitude REAL,
            longitude REAL,
            severity TEXT NOT NULL,
            cause TEXT,
            description TEXT,
            status TEXT NOT NULL DEFAULT 'Reported',
            reported_by TEXT,
            created_at TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS livestock_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            owner_name TEXT NOT NULL,
            animal_type TEXT NOT NULL,
            count INTEGER NOT NULL,
            zone_id INTEGER,
            recorded_date TEXT NOT NULL,
            created_at TEXT NOT NULL,
            FOREIGN KEY (zone_id) REFERENCES grazing_zones (id)
        )
    """)

    conn.commit()
    conn.close()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@app.route("/")
def dashboard():
    conn = get_db()
    stats = {
        "wildlife": conn.execute("SELECT COUNT(*) FROM wildlife_sightings").fetchone()[0],
        "zones": conn.execute("SELECT COUNT(*) FROM grazing_zones").fetchone()[0],
        "degradation": conn.execute("SELECT COUNT(*) FROM degradation_reports").fetchone()[0],
        "livestock_units": conn.execute("SELECT COALESCE(SUM(count),0) FROM livestock_records").fetchone()[0],
    }
    recent_wildlife = conn.execute(
        "SELECT * FROM wildlife_sightings ORDER BY id DESC LIMIT 5"
    ).fetchall()
    recent_degradation = conn.execute(
        "SELECT * FROM degradation_reports ORDER BY id DESC LIMIT 5"
    ).fetchall()
    conn.close()
    return render_template(
        "index.html", stats=stats,
        recent_wildlife=recent_wildlife,
        recent_degradation=recent_degradation,
    )


# ---------------------------------------------------------------------------
# 1. Wildlife Monitoring
# ---------------------------------------------------------------------------

@app.route("/wildlife", methods=["GET", "POST"])
def wildlife():
    if request.method == "POST":
        species = request.form.get("species", "").strip()
        count = request.form.get("count", "1")
        lat = request.form.get("latitude") or None
        lng = request.form.get("longitude") or None
        notes = request.form.get("notes", "").strip()
        recorded_by = request.form.get("recorded_by", "").strip()

        if not species:
            flash("Species is required.", "error")
            return redirect(url_for("wildlife"))

        photo_filename = None
        photo = request.files.get("photo")
        if photo and photo.filename and allowed_file(photo.filename):
            photo_filename = f"{int(datetime.now().timestamp())}_{secure_filename(photo.filename)}"
            photo.save(os.path.join(app.config["UPLOAD_FOLDER"], photo_filename))

        conn = get_db()
        conn.execute(
            """INSERT INTO wildlife_sightings
               (species, count, latitude, longitude, photo_filename, notes, recorded_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (species, count, lat, lng, photo_filename, notes, recorded_by, now()),
        )
        conn.commit()
        conn.close()
        flash(f"Sighting of {species} recorded.", "success")
        return redirect(url_for("wildlife"))

    conn = get_db()
    sightings = conn.execute(
        "SELECT * FROM wildlife_sightings ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template("wildlife.html", sightings=sightings)


# ---------------------------------------------------------------------------
# 2. Grazing Zone Mapping
# ---------------------------------------------------------------------------

@app.route("/grazing", methods=["GET", "POST"])
def grazing():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        lat = request.form.get("latitude") or None
        lng = request.form.get("longitude") or None
        capacity = request.form.get("capacity") or None
        status = request.form.get("status", "Open")
        notes = request.form.get("notes", "").strip()

        if not name:
            flash("Zone name is required.", "error")
            return redirect(url_for("grazing"))

        conn = get_db()
        conn.execute(
            """INSERT INTO grazing_zones
               (name, latitude, longitude, capacity_livestock_units, status, notes, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (name, lat, lng, capacity, status, notes, now()),
        )
        conn.commit()
        conn.close()
        flash(f"Grazing zone '{name}' mapped.", "success")
        return redirect(url_for("grazing"))

    conn = get_db()
    zones = conn.execute("SELECT * FROM grazing_zones ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("grazing.html", zones=zones)


# ---------------------------------------------------------------------------
# 3. Land Degradation Reporting
# ---------------------------------------------------------------------------

@app.route("/degradation", methods=["GET", "POST"])
def degradation():
    if request.method == "POST":
        location = request.form.get("location", "").strip()
        lat = request.form.get("latitude") or None
        lng = request.form.get("longitude") or None
        severity = request.form.get("severity", "Moderate")
        cause = request.form.get("cause", "").strip()
        description = request.form.get("description", "").strip()
        reported_by = request.form.get("reported_by", "").strip()

        if not location:
            flash("Location is required.", "error")
            return redirect(url_for("degradation"))

        conn = get_db()
        conn.execute(
            """INSERT INTO degradation_reports
               (location, latitude, longitude, severity, cause, description, status, reported_by, created_at)
               VALUES (?, ?, ?, ?, ?, ?, 'Reported', ?, ?)""",
            (location, lat, lng, severity, cause, description, reported_by, now()),
        )
        conn.commit()
        conn.close()
        flash("Degradation report submitted.", "success")
        return redirect(url_for("degradation"))

    conn = get_db()
    reports = conn.execute(
        "SELECT * FROM degradation_reports ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return render_template("degradation.html", reports=reports)


@app.route("/degradation/<int:report_id>/status", methods=["POST"])
def update_degradation_status(report_id):
    new_status = request.form.get("status", "Reported")
    conn = get_db()
    conn.execute(
        "UPDATE degradation_reports SET status = ? WHERE id = ?",
        (new_status, report_id),
    )
    conn.commit()
    conn.close()
    flash("Report status updated.", "success")
    return redirect(url_for("degradation"))


# ---------------------------------------------------------------------------
# 4. Livestock Tracking
# ---------------------------------------------------------------------------

@app.route("/livestock", methods=["GET", "POST"])
def livestock():
    conn = get_db()

    if request.method == "POST":
        owner_name = request.form.get("owner_name", "").strip()
        animal_type = request.form.get("animal_type", "").strip()
        count = request.form.get("count", "0")
        zone_id = request.form.get("zone_id") or None
        recorded_date = request.form.get("recorded_date") or datetime.now().strftime("%Y-%m-%d")

        if not owner_name or not animal_type:
            flash("Owner name and animal type are required.", "error")
            return redirect(url_for("livestock"))

        conn.execute(
            """INSERT INTO livestock_records
               (owner_name, animal_type, count, zone_id, recorded_date, created_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (owner_name, animal_type, count, zone_id, recorded_date, now()),
        )
        conn.commit()
        conn.close()
        flash(f"Livestock record for {owner_name} saved.", "success")
        return redirect(url_for("livestock"))

    records = conn.execute("""
        SELECT livestock_records.*, grazing_zones.name AS zone_name
        FROM livestock_records
        LEFT JOIN grazing_zones ON livestock_records.zone_id = grazing_zones.id
        ORDER BY livestock_records.id DESC
    """).fetchall()
    zones = conn.execute("SELECT id, name FROM grazing_zones ORDER BY name").fetchall()
    conn.close()
    return render_template("livestock.html", records=records, zones=zones)


if __name__ == "__main__":
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    init_db()
    app.run(debug=True)
