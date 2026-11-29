import os
import re
import secrets
from datetime import timedelta

import mysql.connector
from flask import Flask, jsonify, render_template, request
from mysql.connector import errorcode
from admin import admin
from database import connect_db

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024
app.config.update(
    SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_NAME="hackstart_session",
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE") == "1",
    PERMANENT_SESSION_LIFETIME=timedelta(hours=8),
)
app.register_blueprint(admin)
TRACKS = ("App Mavericks", "Social Impact", "Smart Solutions")


@app.get("/")
def home():
    return render_template("index.html", tracks=TRACKS)


@app.post("/register")
def register():
    data = request.form
    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    track = data.get("track", "")
    if not 1 <= len(name) <= 100:
        return jsonify(message="Enter your name using up to 100 characters."), 400
    if len(email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify(message="Enter a valid email address."), 400
    if track not in TRACKS:
        return jsonify(message="Choose one of the three challenge tracks."), 400
    if data.get("eligible") != "yes":
        return jsonify(message="Confirm that you are a first-year RIT student."), 400

    try:
        with connect_db() as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO registrations (student_name, email, track) VALUES (%s, %s, %s)",
                    (name, email, track),
                )
            connection.commit()
    except mysql.connector.IntegrityError as exc:
        if exc.errno == errorcode.ER_DUP_ENTRY:
            return jsonify(message="This email is already registered for HackStart 2026."), 409
        raise
    except (mysql.connector.Error, ValueError):
        app.logger.error("Registration database unavailable or incorrectly configured.")
        return jsonify(message="Registration is temporarily unavailable. Please try again or contact a coordinator."), 503
    return jsonify(message="You’re registered for HackStart 2026."), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5050")))

