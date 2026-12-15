
from flask import Flask, render_template, jsonify, request
import sqlite3

app = Flask(__name__)


# CREATE DATABASE
def create_database():

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id TEXT UNIQUE,
            applicant_name TEXT,
            job_role TEXT,
            status TEXT
        )
    """)

    # ADD DOB COLUMN TO EXISTING DATABASE
    columns = [column[1] for column in cursor.execute(
        "PRAGMA table_info(applications)"
    ).fetchall()]

    if "date_of_birth" not in columns:
        cursor.execute("""
            ALTER TABLE applications
            ADD COLUMN date_of_birth TEXT
        """)

    cursor.execute("""
        INSERT OR IGNORE INTO applications
        (application_id, applicant_name, job_role, status)
        VALUES (?, ?, ?, ?)
    """, (
        'APP001',
        'Dharshini',
        'Web Developer',
        'Application Received'
    ))

    conn.commit()
    conn.close()


# DATABASE CONNECTION
def get_db_connection():

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row

    return conn


# HOME PAGE
@app.route("/")
def home():

    return render_template("index.html")


# REGISTER PAGE
@app.route("/register")
def register():

    return render_template("register.html")


# ADMIN PAGE
@app.route("/admin")
def admin():

    return render_template("admin.html")


# VIEW ALL APPLICATIONS
@app.route("/applications")
def view_applications():

    conn = get_db_connection()

    applications = conn.execute(
        "SELECT * FROM applications ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return jsonify([
        {
            "application_id": application["application_id"],
            "name": application["applicant_name"],
            "role": application["job_role"],
            "date_of_birth": application["date_of_birth"],
            "status": application["status"]
        }
        for application in applications
    ])


# REGISTER NEW APPLICATION
@app.route("/register", methods=["POST"])
def register_application():

    application_id = request.form["application_id"]
    applicant_name = request.form["applicant_name"]
    job_role = request.form["job_role"]
    date_of_birth = request.form["date_of_birth"]

    conn = get_db_connection()

    try:

        conn.execute("""
            INSERT INTO applications
            (application_id, applicant_name, job_role, date_of_birth, status)
            VALUES (?, ?, ?, ?, ?)
        """, (
            application_id,
            applicant_name,
            job_role,
            date_of_birth,
            "Application Received"
        ))

        conn.commit()

        return jsonify({
            "message": "Registration Successful!"
        })

    except sqlite3.IntegrityError:

        return jsonify({
            "message": "Application ID already exists!"
        })

    finally:

        conn.close()


# UPDATE APPLICATION STATUS
@app.route("/update-status", methods=["POST"])
def update_status():

    application_id = request.form["application_id"]
    status = request.form["status"]

    conn = get_db_connection()

    cursor = conn.execute("""
        UPDATE applications
        SET status = ?
        WHERE application_id = ?
    """, (
        status,
        application_id
    ))

    conn.commit()

    updated = cursor.rowcount

    conn.close()

    if updated > 0:

        return jsonify({
            "message": "Status Updated Successfully!"
        })

    return jsonify({
        "message": "Application ID not found!"
    })


# CHECK APPLICATION STATUS
@app.route("/check-status/<application_id>")
def check_status(application_id):

    conn = get_db_connection()

    application = conn.execute("""
        SELECT * FROM applications
        WHERE application_id = ?
    """, (application_id,)).fetchone()

    conn.close()

    if application:

        return jsonify({
            "status": application["status"],
            "name": application["applicant_name"],
            "role": application["job_role"],
            "date_of_birth": application["date_of_birth"]
        })

    return jsonify({
        "message": "Application not found"
    })


# RUN APPLICATION
if __name__ == "__main__":

    create_database()

    app.run(host="0.0.0.0", port=5000, debug=True)
