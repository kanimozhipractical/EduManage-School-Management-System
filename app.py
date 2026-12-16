from flask import Flask, render_template, request, redirect, url_for, session, flash
from db_connection import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv

load_dotenv()
from werkzeug.utils import secure_filename
import qrcode
import io
import base64

app = Flask(__name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg"}

UPLOAD_FOLDER = os.path.join(
    app.root_path, "static", "uploads"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

app.secret_key = os.getenv("SECRET_KEY")
print("FLASK STATIC FOLDER:", app.static_folder)
print("UPLOAD FOLDER:", UPLOAD_FOLDER)
print(
    "PHOTO EXISTS:",
    os.path.exists(
        os.path.join(UPLOAD_FOLDER, "student_3.jpg")
    )
)
@app.route("/")
def home():
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT * FROM admins WHERE username = %s",
                (username,)
            )

            admin = cursor.fetchone()

            cursor.close()
            connection.close()

            if admin and check_password_hash(admin["password"], password):

                session["admin_id"] = admin["admin_id"]
                session["admin_username"] = admin["username"]

                return redirect(url_for("dashboard"))

            else:
                flash("Invalid Username or Password!", "error")

        else:
            flash("Database Connection Failed!", "error")

    return render_template("login.html")



@app.route("/dashboard")
def dashboard():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    total_students = 0
    male_students = 0
    female_students = 0
    total_classes = 0

    total_present = 0
    total_absent = 0
    total_late = 0
    attendance_percentage = 0

    # Fees Summary
    total_fees = 0
    total_collected = 0
    pending_amount = 0
    total_fee_records = 0

    # Recent Activities
    recent_activities = []

    if connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("SELECT COUNT(*) AS total FROM students")
        total_students = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM students WHERE gender = 'Male'"
        )
        male_students = cursor.fetchone()["total"]

        cursor.execute(
            "SELECT COUNT(*) AS total FROM students WHERE gender = 'Female'"
        )
        female_students = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(DISTINCT class_name) AS total
            FROM students
            WHERE class_name IS NOT NULL AND class_name != ''
        """)
        total_classes = cursor.fetchone()["total"]

        # Attendance Summary
        cursor.execute("""
            SELECT
                COUNT(CASE WHEN status = 'Present' THEN 1 END) AS present,
                COUNT(CASE WHEN status = 'Absent' THEN 1 END) AS absent,
                COUNT(CASE WHEN status = 'Late' THEN 1 END) AS late,
                COUNT(*) AS total
            FROM attendance
        """)

        attendance_data = cursor.fetchone()

        total_present = attendance_data["present"]
        total_absent = attendance_data["absent"]
        total_late = attendance_data["late"]

        total_attendance = attendance_data["total"]

        if total_attendance > 0:
            attendance_percentage = round(
                (total_present / total_attendance) * 100, 2
            )

        # Fees Summary
        cursor.execute("""
            SELECT
                COALESCE(SUM(total_amount), 0) AS total_fees,
                COALESCE(SUM(paid_amount), 0) AS total_collected,
                COALESCE(SUM(total_amount - paid_amount), 0) AS pending_amount,
                COUNT(*) AS total_records
            FROM fees
        """)

        fees_data = cursor.fetchone()

        total_fees = fees_data["total_fees"]
        total_collected = fees_data["total_collected"]
        pending_amount = fees_data["pending_amount"]
        total_fee_records = fees_data["total_records"]

        # Recent Activities
        cursor.execute("""
            SELECT activity, activity_date
            FROM (
                SELECT
                    CONCAT(
                        'New student added: ',
                        first_name, ' ',
                        COALESCE(last_name, '')
                    ) AS activity,
                    created_at AS activity_date
                FROM students

                UNION ALL

                SELECT
                    CONCAT('New teacher added: ', teacher_name),
                    created_at
                FROM teachers

                UNION ALL

                SELECT
                    CONCAT('Fee record added: ', fee_type),
                    payment_date
                FROM fees
            ) AS activities
            WHERE activity_date IS NOT NULL
            ORDER BY activity_date DESC
            LIMIT 5
        """)

        recent_activities = cursor.fetchall()

        cursor.close()
        connection.close()

    return render_template(
        "dashboard.html",
        total_students=total_students,
        male_students=male_students,
        female_students=female_students,
        total_classes=total_classes,
        total_present=total_present,
        total_absent=total_absent,
        total_late=total_late,
        attendance_percentage=attendance_percentage,
        total_fees=total_fees,
        total_collected=total_collected,
        pending_amount=pending_amount,
        total_fee_records=total_fee_records,
        recent_activities=recent_activities
    )

@app.route("/public-demo")
def public_demo():

    return render_template(
        "public_demo.html",
        total_students=120,
        male_students=65,
        female_students=55,
        total_classes=8,
        total_present=105,
        total_absent=10,
        total_late=5,
        attendance_percentage=87.5,
        total_fees=500000,
        total_collected=400000,
        pending_amount=100000,
        total_fee_records=120,
        recent_activities=[
            {"activity": "New student added: Demo Student 1"},
            {"activity": "New teacher added: Demo Teacher 1"},
            {"activity": "Fee record added: Tuition Fee"}
        ]
    )


@app.route("/public-demo/<section>")
def public_demo_section(section):

    demo_data = {
        "students": {
            "title": "Student Management",
            "columns": ["Student ID", "Name", "Class", "Gender"],
            "rows": [
                ["ST001", "Kumar", "10-A", "Male"],
                ["ST002", "Priya", "10-B", "Female"],
                ["ST003", "Kavin", "9-A", "Male"]
            ]
        },

        "teachers": {
            "title": "Teacher Management",
            "columns": ["Teacher ID", "Name", "Subject"],
            "rows": [
                ["T001", "Anitha", "Physics"],
                ["T002", "Karthik", "Mathematics"],
                ["T003", "Meena", "English"]
            ]
        },

        "classes": {
            "title": "Class Management",
            "columns": ["Class", "Section", "Academic Year"],
            "rows": [
                ["10", "A", "2026-2027"],
                ["10", "B", "2026-2027"],
                ["9", "A", "2026-2027"]
            ]
        },

        "attendance": {
            "title": "Attendance Management",
            "columns": ["Student", "Date", "Status"],
            "rows": [
                ["Kumar", "16-12-2026", "Present"],
                ["Priya", "16-12-2026", "Absent"],
                ["Kavin", "16-12-2026", "Late"]
            ]
        },

        "marks": {
            "title": "Marks Management",
            "columns": ["Student", "Subject", "Marks"],
            "rows": [
                ["Kumar", "Mathematics", "85/100"],
                ["Priya", "Science", "92/100"],
                ["Kavin", "English", "78/100"]
            ]
        },

        "fees": {
            "title": "Fees Management",
            "columns": ["Student", "Fee Type", "Amount", "Status"],
            "rows": [
                ["Kumar", "Tuition Fee", "₹10,000", "Paid"],
                ["Priya", "Tuition Fee", "₹10,000", "Pending"],
                ["Kavin", "Tuition Fee", "₹10,000", "Partial"]
            ]
        }
    }

    if section not in demo_data:
        return "Demo page not found", 404

    return render_template(
        "public_demo_section.html",
        data=demo_data[section]
    )


@app.route("/admin-profile")
def admin_profile():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT admin_id, username, email, created_at FROM admins WHERE admin_id = %s",
            (session["admin_id"],)
        )

        admin = cursor.fetchone()

        cursor.close()
        connection.close()

        return render_template("admin_profile.html", admin=admin)

    return "Database connection failed"

@app.route("/edit-admin-profile", methods=["GET", "POST"])
def edit_admin_profile():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            username = request.form["username"]
            email = request.form["email"]

            cursor.execute("""
                UPDATE admins
                SET username = %s, email = %s
                WHERE admin_id = %s
            """, (username, email, session["admin_id"]))

            connection.commit()

            session["admin_username"] = username

            cursor.close()
            connection.close()

            return redirect(url_for("admin_profile"))

        cursor.execute("""
            SELECT username, email
            FROM admins
            WHERE admin_id = %s
        """, (session["admin_id"],))

        admin = cursor.fetchone()

        cursor.close()
        connection.close()

        return render_template("edit_admin_profile.html", admin=admin)

    return "Database connection failed"

@app.route("/change-password", methods=["GET", "POST"])
def change_password():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":

        current_password = request.form["current_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        connection = get_db_connection()

        if connection:
            cursor = connection.cursor(dictionary=True)

            cursor.execute(
                "SELECT password FROM admins WHERE admin_id = %s",
                (session["admin_id"],)
            )

            admin = cursor.fetchone()

            if admin and check_password_hash(admin["password"], current_password):

                if new_password != confirm_password:
                    flash("New passwords do not match!", "error")

                elif len(new_password) < 8:
                    flash("Password must contain at least 8 characters!", "error")

                else:
                    hashed_password = generate_password_hash(new_password)

                    cursor.execute(
                        "UPDATE admins SET password = %s WHERE admin_id = %s",
                        (hashed_password, session["admin_id"])
                    )

                    connection.commit()

                    flash("Password changed successfully! Please login again.", "success")

                    cursor.close()
                    connection.close()

                    session.clear()

                    return redirect(url_for("login"))
            else:
                flash("Current password is incorrect!", "error")

            cursor.close()
            connection.close()

        else:
            flash("Database connection failed!", "error")

    return render_template("change_password.html")





@app.route("/students", methods=["GET", "POST"])
def students():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        try:
            photo_file = request.files.get("photo")

            # Validate photo
            if photo_file and photo_file.filename:
                if not allowed_file(photo_file.filename):
                    raise ValueError("Only JPG, JPEG and PNG photos are allowed!")

            query = """
                INSERT INTO students
                (admission_number, first_name, last_name, gender,
                 date_of_birth, email, phone, class_name, section,
                 parent_name, parent_phone, address)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """

            values = (
                request.form["admission_number"],
                request.form["first_name"],
                request.form["last_name"],
                request.form["gender"],
                request.form["date_of_birth"] or None,
                request.form["email"],
                request.form["phone"],
                request.form["class_name"],
                request.form["section"],
                request.form["parent_name"],
                request.form["parent_phone"],
                request.form["address"]
            )

            cursor.execute(query, values)
            student_id = cursor.lastrowid

            # Save student photo
            if photo_file and photo_file.filename:

                extension = secure_filename(
                    photo_file.filename
                ).rsplit(".", 1)[1].lower()

                filename = f"student_{student_id}.{extension}"

                photo_file.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        filename
                    )
                )

                photo_path = f"uploads/{filename}"

                cursor.execute(
                    "UPDATE students SET photo = %s WHERE student_id = %s",
                    (photo_path, student_id)
                )

            connection.commit()
            flash("Student added successfully!", "success")

        except Exception as e:
            connection.rollback()
            flash(f"Error: {e}", "error")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("students"))

    cursor.execute("SELECT * FROM students ORDER BY student_id DESC")
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("students.html", students=student_list)

@app.route("/delete-student/<int:student_id>", methods=["POST"])
def delete_student(student_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if not connection:
        return "Database Connection Failed!"

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,)
        )
        connection.commit()
        flash("Student deleted successfully!", "success")

    except Exception as e:
        connection.rollback()
        flash(f"Unable to delete student: {e}", "error")

    finally:
        cursor.close()
        connection.close()

    return redirect(url_for("students"))

@app.route("/view_student/<int:student_id>")
def view_student(student_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM students WHERE student_id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        cursor.close()
        connection.close()

        if student:
            return render_template("view_student.html", student=student)

    flash("Student not found!", "error")
    return redirect(url_for("students"))

@app.route("/edit_student/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":
            
            data = (
                request.form["admission_number"],
                request.form["first_name"],
                request.form["last_name"],
                request.form["gender"],
                request.form["date_of_birth"],
                request.form["email"],
                request.form["phone"],
                request.form["class_name"],
                request.form["section"],
                request.form["parent_name"],
                request.form["parent_phone"],
                request.form["address"],
                student_id
            )

            cursor.execute("""
                UPDATE students SET
                admission_number=%s, first_name=%s, last_name=%s,
                gender=%s, date_of_birth=%s, email=%s, phone=%s,
                class_name=%s, section=%s, parent_name=%s,
                parent_phone=%s, address=%s
                WHERE student_id=%s
            """, data)

            connection.commit()
            cursor.close()
            connection.close()

            flash("Student Updated Successfully!", "success")
            return redirect(url_for("students"))

        cursor.execute(
            "SELECT * FROM students WHERE student_id=%s",
            (student_id,)
        )
        student = cursor.fetchone()

        cursor.close()
        connection.close()

        if student:
            return render_template("edit_student.html", student=student)

    return redirect(url_for("students"))



@app.route("/attendance", methods=["GET", "POST"])
def attendance():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            cursor.execute("SELECT student_id FROM students")
            student_rows = cursor.fetchall()

            for student in student_rows:
                student_id = student["student_id"]

                status = request.form.get(f"status_{student_id}")
                remarks = request.form.get(f"remarks_{student_id}", "")

                if status in ("Present", "Absent", "Late"):
                    cursor.execute("""
                        INSERT INTO attendance
                        (student_id, attendance_date, status, remarks)
                        VALUES (%s, CURDATE(), %s, %s)
                        ON DUPLICATE KEY UPDATE
                        status = VALUES(status),
                        remarks = VALUES(remarks)
                    """, (student_id, status, remarks))

            connection.commit()
            cursor.close()
            connection.close()

            return redirect(url_for("attendance"))

        cursor.execute(
            "SELECT * FROM students ORDER BY student_id DESC"
        )
        students = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "attendance.html",
            students=students
        )

    return "Database Connection Failed!"


@app.route("/attendance-history")
def attendance_history():
    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        selected_date = request.args.get("date")

        if selected_date:
            cursor.execute("""
                SELECT
                    attendance.attendance_id,
                    students.student_id,
                    CONCAT_WS(' ', students.first_name, students.last_name) AS student_name,
                    attendance.attendance_date,
                    attendance.status,
                    attendance.remarks
                FROM attendance
                JOIN students
                ON attendance.student_id = students.student_id
                WHERE attendance.attendance_date = %s
                ORDER BY attendance.attendance_date DESC
            """, (selected_date,))
        else:
            cursor.execute("""
                SELECT
                    attendance.attendance_id,
                    students.student_id,
                    CONCAT_WS(' ', students.first_name, students.last_name) AS student_name,
                    attendance.attendance_date,
                    attendance.status,
                    attendance.remarks
                FROM attendance
                JOIN students
                ON attendance.student_id = students.student_id
                ORDER BY attendance.attendance_date DESC
            """)

        records = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "attendance_history.html",
            records=records,
            selected_date=selected_date
        )

    return "Database Connection Failed!"

@app.route("/attendance-report")
def attendance_report():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)
        selected_student = request.args.get("student_id")

        cursor.execute("""
            SELECT
                students.student_id,
                students.admission_number,
                CONCAT_WS(' ', students.first_name, students.last_name) AS student_name,
                COUNT(attendance.attendance_id) AS total_days,
                COUNT(CASE WHEN attendance.status = 'Present' THEN 1 END) AS present_days,
                COUNT(CASE WHEN attendance.status = 'Absent' THEN 1 END) AS absent_days,
                COUNT(CASE WHEN attendance.status = 'Late' THEN 1 END) AS late_days,
                ROUND(
                    COUNT(CASE WHEN attendance.status = 'Present' THEN 1 END)
                    * 100.0 / NULLIF(COUNT(attendance.attendance_id), 0),
                    2
                ) AS attendance_percentage
            FROM students
            LEFT JOIN attendance
            ON students.student_id = attendance.student_id
            WHERE (%s IS NULL OR students.student_id = %s)
            GROUP BY students.student_id,
                     students.admission_number,
                     students.first_name,
                     students.last_name
            ORDER BY students.student_id
        """, (selected_student, selected_student))

        reports = cursor.fetchall()
        cursor.execute("""
            SELECT
                student_id,
                admission_number,
                CONCAT_WS(' ', first_name, last_name) AS student_name
            FROM students
            ORDER BY first_name
        """)

        students = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "attendance_report.html",
            reports=reports,
            students=students,
            selected_student=selected_student
        )

    return "Database Connection Failed!"


@app.route("/marks", methods=["GET", "POST"])
def marks():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            student_id = request.form["student_id"]
            subject_id = request.form["subject_id"]
            exam_name = request.form["exam_name"]
            total_marks = float(request.form["total_marks"])
            obtained_marks = float(request.form["obtained_marks"])
            exam_date = request.form["exam_date"]

            if total_marks <= 0 or obtained_marks < 0 or obtained_marks > total_marks:
                cursor.close()
                connection.close()
                return "Invalid marks! Obtained marks must be between 0 and total marks."

            cursor.execute("""
                INSERT INTO marks
                (student_id, subject_id, exam_name,
                 total_marks, obtained_marks, exam_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                student_id,
                subject_id,
                exam_name,
                total_marks,
                obtained_marks,
                exam_date
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("marks"))

        # Students List
        cursor.execute("""
            SELECT student_id, admission_number,
                   CONCAT_WS(' ', first_name, last_name) AS student_name
            FROM students
            ORDER BY first_name
        """)

        students = cursor.fetchall()

        # Subjects List
        cursor.execute("""
            SELECT subject_id, subject_name
            FROM subjects
            ORDER BY subject_name
        """)

        subjects = cursor.fetchall()

        # Marks Records
        cursor.execute("""
            SELECT
                marks.mark_id,
                students.admission_number,
                CONCAT_WS(' ', students.first_name, students.last_name) AS student_name,
                subjects.subject_name,
                marks.exam_name,
                marks.total_marks,
                marks.obtained_marks,
                marks.exam_date
            FROM marks
            JOIN students
                ON marks.student_id = students.student_id
            JOIN subjects
                ON marks.subject_id = subjects.subject_id
            ORDER BY marks.mark_id DESC
        """)

        marks_records = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "marks.html",
            students=students,
            subjects=subjects,
            marks_records=marks_records
        )

    return "Database Connection Failed!"

@app.route("/student-report-card/<int:student_id>")
def student_report_card(student_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        # Student Details
        cursor.execute("""
            SELECT
                student_id,
                admission_number,
                CONCAT_WS(' ', first_name, last_name) AS student_name,
                gender,
                class_name,
                section
            FROM students
            WHERE student_id = %s
        """, (student_id,))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found", 404

        # Student Marks
        cursor.execute("""
            SELECT
                subjects.subject_name,
                marks.exam_name,
                marks.total_marks,
                marks.obtained_marks,
                marks.exam_date
            FROM marks
            JOIN subjects
                ON marks.subject_id = subjects.subject_id
            WHERE marks.student_id = %s
            ORDER BY marks.exam_date DESC, subjects.subject_name
        """, (student_id,))

        marks_records = cursor.fetchall()

        cursor.close()
        connection.close()

        total_marks = sum(float(row["total_marks"]) for row in marks_records)
        obtained_marks = sum(float(row["obtained_marks"]) for row in marks_records)

        percentage = (
            (obtained_marks / total_marks) * 100
            if total_marks > 0 else 0
        )

        if percentage >= 90:
            grade = "A+"
        elif percentage >= 80:
            grade = "A"
        elif percentage >= 70:
            grade = "B"
        elif percentage >= 60:
            grade = "C"
        elif percentage >= 50:
            grade = "D"
        else:
            grade = "F"

        return render_template(
            "student_report_card.html",
            student=student,
            marks_records=marks_records,
            total_marks=total_marks,
            obtained_marks=obtained_marks,
            percentage=percentage,
            grade=grade
        )

    return "Database Connection Failed!"


def generate_student_qr(student_id):

    student_url = f"http://10.90.103.55:5000/student-id-card/{student_id}"

    qr = qrcode.make(student_url)

    buffer = io.BytesIO()
    qr.save(buffer, format="PNG")

    qr_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return qr_base64
@app.route("/student-id-card/<int:student_id>")
def student_id_card(student_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                student_id,
                admission_number,
                CONCAT_WS(' ', first_name, last_name) AS student_name,
                gender,
                phone,
                class_name,
                section,
                photo
            FROM students
            WHERE student_id = %s
        """, (student_id,))

        student = cursor.fetchone()

        cursor.close()
        connection.close()

        if student:
            qr_code = generate_student_qr(student_id)

            return render_template(
                "student_id_card.html",
                student=student,
                qr_code=qr_code
            )

        return "Student not found", 404

    return "Database Connection Failed!"

@app.route("/edit-marks/<int:mark_id>", methods=["GET", "POST"])
def edit_marks(mark_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            exam_name = request.form["exam_name"]
            total_marks = float(request.form["total_marks"])
            obtained_marks = float(request.form["obtained_marks"])
            exam_date = request.form["exam_date"]

            if total_marks <= 0 or obtained_marks < 0 or obtained_marks > total_marks:
                cursor.close()
                connection.close()
                return "Invalid marks! Obtained marks must be between 0 and total marks."

            cursor.execute("""
                UPDATE marks
                SET exam_name = %s,
                    total_marks = %s,
                    obtained_marks = %s,
                    exam_date = %s
                WHERE mark_id = %s
            """, (
                exam_name,
                total_marks,
                obtained_marks,
                exam_date,
                mark_id
            ))

            connection.commit()
            cursor.close()
            connection.close()

            return redirect(url_for("marks"))

        cursor.execute("""
            SELECT *
            FROM marks
            WHERE mark_id = %s
        """, (mark_id,))

        mark = cursor.fetchone()

        cursor.close()
        connection.close()

        if mark:
            return render_template("edit_marks.html", mark=mark)

        return "Marks record not found!"

    return "Database Connection Failed!"

@app.route("/delete-marks/<int:mark_id>", methods=["POST"])
def delete_marks(mark_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM marks
            WHERE mark_id = %s
        """, (mark_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("marks"))

    return "Database Connection Failed!"


@app.route("/teachers", methods=["GET", "POST"])
def teachers():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            teacher_name = request.form["teacher_name"]
            email = request.form["email"]
            phone = request.form["phone"]
            subject = request.form["subject"]
            qualification = request.form["qualification"]
            joining_date = request.form["joining_date"]
            address = request.form["address"]

            cursor.execute("""
                INSERT INTO teachers
                (teacher_name, email, phone, subject,
                 qualification, joining_date, address)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                teacher_name,
                email,
                phone,
                subject,
                qualification,
                joining_date,
                address
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("teachers"))

        cursor.execute("""
            SELECT *
            FROM teachers
            ORDER BY teacher_id DESC
        """)

        teachers_list = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "teachers.html",
            teachers=teachers_list
        )

    return "Database Connection Failed!"


@app.route("/edit-teacher/<int:teacher_id>", methods=["GET", "POST"])
def edit_teacher(teacher_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            teacher_name = request.form["teacher_name"]
            email = request.form.get("email") or None
            phone = request.form.get("phone")
            subject = request.form.get("subject")
            qualification = request.form.get("qualification")
            joining_date = request.form.get("joining_date") or None
            address = request.form.get("address")

            cursor.execute("""
                UPDATE teachers
                SET teacher_name = %s,
                    email = %s,
                    phone = %s,
                    subject = %s,
                    qualification = %s,
                    joining_date = %s,
                    address = %s
                WHERE teacher_id = %s
            """, (
                teacher_name,
                email,
                phone,
                subject,
                qualification,
                joining_date,
                address,
                teacher_id
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("teachers"))

        cursor.execute("""
            SELECT *
            FROM teachers
            WHERE teacher_id = %s
        """, (teacher_id,))

        teacher = cursor.fetchone()

        cursor.close()
        connection.close()

        if teacher:
            return render_template("edit_teacher.html", teacher=teacher)

        return "Teacher not found!"

    return "Database Connection Failed!"


@app.route("/delete-teacher/<int:teacher_id>", methods=["POST"])
def delete_teacher(teacher_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM teachers
            WHERE teacher_id = %s
        """, (teacher_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("teachers"))

    return "Database Connection Failed!"

@app.route("/classes", methods=["GET", "POST"])
def classes():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            class_name = request.form["class_name"]
            section = request.form["section"]
            class_teacher_id = request.form.get("class_teacher_id") or None
            academic_year = request.form.get("academic_year") or None

            cursor.execute("""
                INSERT INTO classes
                (class_name, section, class_teacher_id, academic_year)
                VALUES (%s, %s, %s, %s)
            """, (
                class_name,
                section,
                class_teacher_id,
                academic_year
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("classes"))

        cursor.execute("""
            SELECT *
            FROM teachers
            ORDER BY teacher_name
        """)
        teachers_list = cursor.fetchall()

        cursor.execute("""
            SELECT *
            FROM classes
            ORDER BY class_id DESC
        """)
        classes_list = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "classes.html",
            teachers=teachers_list,
            classes=classes_list
        )

    return "Database Connection Failed!"
@app.route("/edit-class/<int:class_id>", methods=["GET", "POST"])
def edit_class(class_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            class_name = request.form["class_name"]
            section = request.form["section"]
            class_teacher_id = request.form.get("class_teacher_id") or None
            academic_year = request.form.get("academic_year") or None

            cursor.execute("""
                UPDATE classes
                SET class_name = %s,
                    section = %s,
                    class_teacher_id = %s,
                    academic_year = %s
                WHERE class_id = %s
            """, (
                class_name,
                section,
                class_teacher_id,
                academic_year,
                class_id
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("classes"))

        cursor.execute("""
            SELECT *
            FROM classes
            WHERE class_id = %s
        """, (class_id,))

        class_data = cursor.fetchone()

        cursor.execute("""
            SELECT *
            FROM teachers
            ORDER BY teacher_name
        """)

        teachers_list = cursor.fetchall()

        cursor.close()
        connection.close()

        if class_data:
            return render_template(
                "edit_class.html",
                class_data=class_data,
                teachers=teachers_list
            )

        return "Class not found!"

    return "Database Connection Failed!"

@app.route("/delete-class/<int:class_id>", methods=["POST"])
def delete_class(class_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM classes
            WHERE class_id = %s
        """, (class_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("classes"))

    return "Database Connection Failed!"


@app.route("/fees", methods=["GET", "POST"])

def fees():

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            student_id = request.form["student_id"]
            fee_type = request.form["fee_type"]
            total_amount = request.form["total_amount"]
            paid_amount = request.form.get("paid_amount") or 0
            payment_date = request.form.get("payment_date") or None

            total = float(total_amount)
            paid = float(paid_amount)

            if paid >= total:
                payment_status = "Paid"
            elif paid > 0:
                payment_status = "Partial"
            else:
                payment_status = "Pending"

            cursor.execute("""
                INSERT INTO fees
                (student_id, fee_type, total_amount, paid_amount,
                 payment_date, payment_status)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                student_id,
                fee_type,
                total,
                paid,
                payment_date,
                payment_status
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("fees"))

        cursor.execute("""
            SELECT student_id,
                   CONCAT(first_name, ' ', COALESCE(last_name, '')) AS student_name
            FROM students
            ORDER BY first_name
        """)
        students_list = cursor.fetchall()

        cursor.execute("""
            SELECT fees.*,
                   CONCAT(students.first_name, ' ',
                          COALESCE(students.last_name, '')) AS student_name
            FROM fees
            JOIN students
            ON fees.student_id = students.student_id
            ORDER BY fees.fee_id DESC
        """)
        fees_list = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "fees.html",
            students=students_list,
            fees=fees_list
        )

    return "Database Connection Failed!"


@app.route("/edit-fee/<int:fee_id>", methods=["GET", "POST"])
def edit_fee(fee_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        if request.method == "POST":

            fee_type = request.form["fee_type"]
            total = float(request.form["total_amount"])
            paid = float(request.form.get("paid_amount") or 0)
            payment_date = request.form.get("payment_date") or None

            if paid >= total:
                payment_status = "Paid"
            elif paid > 0:
                payment_status = "Partial"
            else:
                payment_status = "Pending"

            cursor.execute("""
                UPDATE fees
                SET fee_type = %s,
                    total_amount = %s,
                    paid_amount = %s,
                    payment_date = %s,
                    payment_status = %s
                WHERE fee_id = %s
            """, (
                fee_type, total, paid,
                payment_date, payment_status, fee_id
            ))

            connection.commit()
            cursor.close()
            connection.close()

            return redirect(url_for("fees"))

        cursor.execute("""
            SELECT * FROM fees
            WHERE fee_id = %s
        """, (fee_id,))

        fee_data = cursor.fetchone()

        cursor.close()
        connection.close()

        if fee_data:
            return render_template("edit_fee.html", fee=fee_data)

        return "Fee record not found!"

    return "Database Connection Failed!"

@app.route("/fee-receipt/<int:fee_id>")
def fee_receipt(fee_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                fees.fee_id,
                fees.student_id,
                CONCAT(students.first_name, ' ',
                       COALESCE(students.last_name, '')) AS student_name,
                fees.fee_type,
                fees.total_amount,
                fees.paid_amount,
                (fees.total_amount - fees.paid_amount) AS pending_amount,
                fees.payment_date,
                fees.payment_status
            FROM fees
            JOIN students
                ON fees.student_id = students.student_id
            WHERE fees.fee_id = %s
        """, (fee_id,))

        fee = cursor.fetchone()

        cursor.close()
        connection.close()

        if fee:
            return render_template("fee_receipt.html", fee=fee)

        return "Fee receipt not found", 404

    return "Database connection failed"



@app.route("/delete-fee/<int:fee_id>", methods=["POST"])
def delete_fee(fee_id):

    if "admin_id" not in session:
        return redirect(url_for("login"))

    connection = get_db_connection()

    if connection:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM fees
            WHERE fee_id = %s
        """, (fee_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("fees"))

    return "Database Connection Failed!"




@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))

print("\nREGISTERED FLASK ROUTES:")
print(app.url_map)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
