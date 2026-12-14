
# EduManage – School Management System

EduManage is a web-based School Management System developed to simplify and manage school administrative activities efficiently.

## Features

- Admin Login and Authentication
- Dashboard with Statistics and Charts
- Student Management (Add, View, Edit, Delete)
- Teacher Management
- Class Management
- Attendance Management and Reports
- Marks Management
- Fees Management and Payment Receipts
- Student Report Cards
- Student ID Cards with Photo Upload and QR Code
- Admin Profile Management
- Change Password
- Search and Filter Options

## Technologies Used

- Python
- Flask
- MySQL
- HTML5
- CSS3
- JavaScript
- Bootstrap Icons
- Chart.js
- QR Code

## Project Structure

- `app.py` – Main Flask application
- `db_connection.py` – Database connection
- `templates/` – HTML templates
- `static/` – CSS, JavaScript and images
- `database/school.sql` – Database structure
- `requirements.txt` – Python dependencies

## Installation

1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using:

   `pip install -r requirements.txt`

4. Create a `.env` file with your own database credentials and secret key.
5. Create the MySQL database using `database/school.sql`.
6. Run the application:

   `python app.py`

7. Open `http://127.0.0.1:5000` in your browser.

## Security

Never upload `.env`, database passwords, student personal information or private photos to GitHub.

## Developer

Developed as an academic project using Python Flask and MySQL.
