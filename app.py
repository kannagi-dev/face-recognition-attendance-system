
from flask import Flask, render_template, request, redirect, url_for, session
from face_recognition import run_recognize_face, mark_attendance
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

import os
import sqlite3

from create_face import capture_faces
from train import run_face_recognition


app = Flask(__name__)

# Temporary development secret.
# Replace this with a secure random secret before deployment.
app.secret_key = "secret123"



def get_db_connection():
    conn = sqlite3.connect("attendance.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    print("MAIN APP.PY HOME ROUTE RUNNING")
    return render_template("pro.html")

# ---------------- LOGIN ----------------

@app.route("/login", methods=["POST"])
def login():

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    conn = get_db_connection()

    # Check admin login
    admin = conn.execute(
        "SELECT * FROM admins WHERE username = ?",
        (username,)
    ).fetchone()

    if admin and check_password_hash(admin["password"], password):

        conn.close()

        session.clear()
        session["user"] = username
        session["role"] = "admin"

        return redirect(url_for("add_student"))

    # Check student login
    student = conn.execute(
        "SELECT * FROM students WHERE username = ?",
        (username,)
    ).fetchone()

    conn.close()

    if student and check_password_hash(student["password"], password):

        session.clear()
        session["user"] = username
        session["role"] = "student"
        session["student_name"] = student["name"]

        return redirect(url_for("face"))

    return "Invalid username or password!"


# ---------------- STUDENT CAMERA PAGE ----------------

@app.route("/face")
def face():

    if "user" not in session:
        return redirect(url_for("home"))

    if session.get("role") != "student":
        return "Access denied!", 403

    return render_template("camera.html")


# ---------------- ADMIN ADD STUDENT PAGE ----------------

@app.route("/add-student", methods=["GET"])
def add_student():

    if "user" not in session:
        return redirect(url_for("home"))

    if session.get("role") != "admin":
        return "Access denied!", 403

    return render_template("add_student.html")


# ---------------- REGISTER NEW STUDENT ----------------

@app.route("/add-student", methods=["POST"])
def register_student():

    if "user" not in session or session.get("role") != "admin":
        return "Access denied!", 403

    student_name = secure_filename(
        request.form.get("student_name", "").strip().lower()
    )

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    print("Student name:", student_name)
    print("Username:", username)
    print("Password received:", bool(password))
    print("Confirm password received:", bool(confirm_password))
    # Validate form
    if not student_name or not username or not password:
        return "All fields are required!"

    if password != confirm_password:
        return "Passwords do not match!"

    if len(password) < 8:
        return "Password must contain at least 8 characters!"

    conn = get_db_connection()

    # Check duplicate username
    existing = conn.execute(
        "SELECT id FROM students WHERE username = ?",
        (username,)
    ).fetchone()

    if existing:
        conn.close()
        return "Username already exists!"

    # Check duplicate student name / face folder
    student_path = os.path.join("dataset", student_name)

    if os.path.exists(student_path):
        conn.close()
        return "Student face data already exists!"

    conn.close()

    # Capture student face images
    count = capture_faces(student_name)

    if count == 0:
        return "No face images captured. Please try again!"

    # Train face recognition model
    try:
        run_face_recognition()
    except Exception as e:
        return f"Face training failed: {e}"

    # Hash password
    hashed_password = generate_password_hash(password)

    # Save student account
    conn = get_db_connection()

    try:
        conn.execute(
            """
            INSERT INTO students (name, username, password)
            VALUES (?, ?, ?)
            """,
            (student_name, username, hashed_password)
        )

        conn.commit()

    except sqlite3.IntegrityError:
        return "Username already exists!"

    finally:
        conn.close()

    return f"Student {student_name} registered successfully!"


# ---------------- FACE RECOGNITION ----------------


@app.route("/recognize", methods=["POST"])
def recognize():

    if "user" not in session or session.get("role") != "student":
        return "Access denied!", 403

    expected_name = session.get("student_name")

    try:
        # Start desktop camera and recognize the face
        detected_name = run_recognize_face()

        # User pressed Q or no face was recognized
        if not detected_name:
            return render_template(
                "result.html",
                user="Unknown",
                status="NOT MARKED"
            )

        # Verify the recognized face belongs to logged-in student
        if detected_name.strip().casefold() != expected_name.strip().casefold():
            return render_template(
                "result.html",
                user="Face does not match your account!",
                status="NOT MARKED"
            )

        # Mark attendance only after identity verification
        status = mark_attendance(detected_name)

        return render_template(
            "result.html",
            user=detected_name,
            status=status
        )

    except Exception as error:
        print("RECOGNITION ERROR:", error)

        return render_template(
            "result.html",
            user="Recognition failed",
            status=str(error)
        )

# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))


# ---------------- RUN APPLICATION ----------------
if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True,
        use_reloader=False
    )