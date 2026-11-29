import hashlib
import os
import secrets
from pathlib import Path
from tempfile import NamedTemporaryFile

import click
import mysql.connector
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, session, url_for
from mysql.connector import errorcode
from werkzeug.security import check_password_hash, generate_password_hash

from database import connect_db

admin = Blueprint("admin", __name__, url_prefix="/admin")
HASH_FILE = Path(__file__).resolve().parent / ".local" / "organizer.hash"


def password_hash():
    if os.environ.get("ADMIN_PASSWORD_HASH"):
        return os.environ["ADMIN_PASSWORD_HASH"]
    try:
        return HASH_FILE.read_text(encoding="ascii").strip()
    except FileNotFoundError:
        return ""


@admin.cli.command("set-password")
@click.password_option(confirmation_prompt=True)
def set_password(password):
    """Set the organizer password for this installation."""
    if os.environ.get("ADMIN_PASSWORD_HASH"):
        raise click.ClickException("Update ADMIN_PASSWORD_HASH in the host configuration.")
    if len(password) < 12:
        raise click.ClickException("Use at least 12 characters.")
    HASH_FILE.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(mode="w", dir=HASH_FILE.parent, delete=False, encoding="ascii") as temp:
        temp.write(generate_password_hash(password))
    os.replace(temp.name, HASH_FILE)
    click.echo("Organizer password saved.")


@admin.before_request
def protect_portal():
    saved_hash = password_hash()
    fingerprint = hashlib.sha256(saved_hash.encode()).hexdigest()
    if request.endpoint != "admin.login" and (
        not saved_hash or session.get("organizer") != fingerprint
    ):
        return redirect(url_for("admin.login"), code=303)
    if request.method == "POST":
        token = session.get("csrf")
        supplied = request.form.get("csrf", "")
        if not token or not secrets.compare_digest(token.encode(), supplied.encode()):
            abort(400, "Your form has expired. Reload the portal and try again.")
    elif "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(32)


@admin.after_request
def private_response(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Frame-Options"] = "DENY"
    return response


@admin.route("/login", methods=["GET", "POST"])
def login():
    saved_hash = password_hash()
    if request.method == "POST":
        if saved_hash and check_password_hash(saved_hash, request.form.get("password", "")):
            session.clear()
            session.permanent = True
            session["organizer"] = hashlib.sha256(saved_hash.encode()).hexdigest()
            session["csrf"] = secrets.token_urlsafe(32)
            return redirect(url_for("admin.roster"), code=303)
        return render_template("admin.html", login=True, configured=bool(saved_hash),
                               error="Sign-in failed. Check the organizer password."), 401
    return render_template("admin.html", login=True, configured=bool(saved_hash))


@admin.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("admin.login"), code=303)


@admin.get("", strict_slashes=False)
def roster():
    try:
        with connect_db() as connection, connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                "SELECT r.id, r.student_name, r.email, r.track, c.checked_in_at "
                "FROM registrations r LEFT JOIN checkins c ON c.registration_id = r.id "
                "ORDER BY r.student_name, r.id"
            )
            students = cursor.fetchall()
    except (mysql.connector.Error, ValueError):
        current_app.logger.error("Could not read the organizer roster.")
        return render_template("admin.html", unavailable=True), 503
    checked = sum(student["checked_in_at"] is not None for student in students)
    return render_template("admin.html", students=students, checked=checked)


@admin.post("/students/<int:student_id>/check-in")
def check_in(student_id):
    state = request.form.get("state")
    if state not in {"present", "pending"}:
        abort(400)
    try:
        with connect_db() as connection, connection.cursor() as cursor:
            cursor.execute("SELECT student_name FROM registrations WHERE id=%s", (student_id,))
            row = cursor.fetchone()
            if row is None:
                abort(404)
            if state == "present":
                try:
                    cursor.execute("INSERT INTO checkins (registration_id) VALUES (%s)", (student_id,))
                except mysql.connector.IntegrityError as exc:
                    if exc.errno != errorcode.ER_DUP_ENTRY:
                        raise
            else:
                cursor.execute("DELETE FROM checkins WHERE registration_id=%s", (student_id,))
            connection.commit()
    except (mysql.connector.Error, ValueError):
        current_app.logger.error("Could not save student check-in.")
        flash("Could not save the change. Check the roster and try again.", "error")
    else:
        flash(f"{row[0]} is checked in." if state == "present" else f"Check-in undone for {row[0]}.")
    return redirect(url_for("admin.roster"), code=303)
