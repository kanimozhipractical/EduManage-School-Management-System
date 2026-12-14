
CREATE DATABASE IF NOT EXISTS school_management;
USE school_management;

-- 1. ADMINS TABLE
CREATE TABLE admins (
    admin_id INT NOT NULL AUTO_INCREMENT,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    password VARCHAR(255) NOT NULL,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (admin_id),
    UNIQUE KEY username (username),
    UNIQUE KEY email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. TEACHERS TABLE
CREATE TABLE teachers (
    teacher_id INT NOT NULL AUTO_INCREMENT,
    teacher_name VARCHAR(150) NOT NULL,
    email VARCHAR(150) DEFAULT NULL,
    phone VARCHAR(15) DEFAULT NULL,
    subject VARCHAR(100) DEFAULT NULL,
    qualification VARCHAR(150) DEFAULT NULL,
    joining_date DATE DEFAULT NULL,
    address TEXT,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (teacher_id),
    UNIQUE KEY email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. CLASSES TABLE
CREATE TABLE classes (
    class_id INT NOT NULL AUTO_INCREMENT,
    class_name VARCHAR(50) NOT NULL,
    section VARCHAR(20) NOT NULL,
    class_teacher_id INT DEFAULT NULL,
    academic_year VARCHAR(20) DEFAULT NULL,
    PRIMARY KEY (class_id),
    UNIQUE KEY class_name (class_name, section, academic_year),
    KEY class_teacher_id (class_teacher_id),
    CONSTRAINT classes_ibfk_1
        FOREIGN KEY (class_teacher_id)
        REFERENCES teachers (teacher_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. STUDENTS TABLE
CREATE TABLE students (
    student_id INT NOT NULL AUTO_INCREMENT,
    admission_number VARCHAR(50) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) DEFAULT NULL,
    gender VARCHAR(20) DEFAULT NULL,
    date_of_birth DATE DEFAULT NULL,
    email VARCHAR(150) DEFAULT NULL,
    phone VARCHAR(15) DEFAULT NULL,
    address TEXT,
    class_name VARCHAR(50) DEFAULT NULL,
    section VARCHAR(20) DEFAULT NULL,
    parent_name VARCHAR(150) DEFAULT NULL,
    parent_phone VARCHAR(15) DEFAULT NULL,
    created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
    photo VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (student_id),
    UNIQUE KEY admission_number (admission_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. SUBJECTS TABLE
CREATE TABLE subjects (
    subject_id INT NOT NULL AUTO_INCREMENT,
    subject_name VARCHAR(100) NOT NULL,
    subject_code VARCHAR(30) DEFAULT NULL,
    class_id INT DEFAULT NULL,
    teacher_id INT DEFAULT NULL,
    PRIMARY KEY (subject_id),
    UNIQUE KEY subject_code (subject_code),
    KEY class_id (class_id),
    KEY teacher_id (teacher_id),
    CONSTRAINT subjects_ibfk_1
        FOREIGN KEY (class_id)
        REFERENCES classes (class_id),
    CONSTRAINT subjects_ibfk_2
        FOREIGN KEY (teacher_id)
        REFERENCES teachers (teacher_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. ATTENDANCE TABLE
CREATE TABLE attendance (
    attendance_id INT NOT NULL AUTO_INCREMENT,
    student_id INT NOT NULL,
    attendance_date DATE NOT NULL,
    status ENUM('Present','Absent','Late') NOT NULL,
    remarks VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (attendance_id),
    UNIQUE KEY student_id (student_id, attendance_date),
    CONSTRAINT attendance_ibfk_1
        FOREIGN KEY (student_id)
        REFERENCES students (student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. FEES TABLE
CREATE TABLE fees (
    fee_id INT NOT NULL AUTO_INCREMENT,
    student_id INT NOT NULL,
    fee_type VARCHAR(100) DEFAULT NULL,
    total_amount DECIMAL(10,2) NOT NULL,
    paid_amount DECIMAL(10,2) DEFAULT '0.00',
    payment_date DATE DEFAULT NULL,
    payment_status ENUM('Paid','Pending','Partial') DEFAULT 'Pending',
    PRIMARY KEY (fee_id),
    KEY student_id (student_id),
    CONSTRAINT fees_ibfk_1
        FOREIGN KEY (student_id)
        REFERENCES students (student_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. MARKS TABLE
CREATE TABLE marks (
    mark_id INT NOT NULL AUTO_INCREMENT,
    student_id INT NOT NULL,
    subject_id INT NOT NULL,
    exam_name VARCHAR(100) DEFAULT NULL,
    total_marks DECIMAL(6,2) DEFAULT NULL,
    obtained_marks DECIMAL(6,2) DEFAULT NULL,
    exam_date DATE DEFAULT NULL,
    PRIMARY KEY (mark_id),
    KEY student_id (student_id),
    KEY subject_id (subject_id),
    CONSTRAINT marks_ibfk_1
        FOREIGN KEY (student_id)
        REFERENCES students (student_id),
    CONSTRAINT marks_ibfk_2
        FOREIGN KEY (subject_id)
        REFERENCES subjects (subject_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
