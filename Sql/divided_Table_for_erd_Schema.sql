-- Normalized schema (3 tables). Run Full_Table.sql first and load the CSV into students_performance.
USE student_performance;

-- Create Students table
CREATE TABLE IF NOT EXISTS students (
    student_id VARCHAR(20) PRIMARY KEY,
    name VARCHAR(100) NOT NULL
);

-- Create Subjects table
CREATE TABLE IF NOT EXISTS subjects (
    subject_id INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100) NOT NULL UNIQUE
);

-- Create Performance Records table
-- (performance is derived from score: High >= 80, Medium >= 60, Low < 60. It is stored here for convenience.)
CREATE TABLE IF NOT EXISTS performance_records (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20) NOT NULL,
    subject_id INT NOT NULL,
    score DECIMAL(5,2),
    date DATE,
    attendance DECIMAL(5,2),
    attendance_imputed TINYINT NOT NULL DEFAULT 0,
    performance VARCHAR(20),

    -- the same student cannot have two records for the same subject on the same day
    UNIQUE KEY uq_student_subject_date (student_id, subject_id, date),

    FOREIGN KEY (student_id)
        REFERENCES students(student_id),

    FOREIGN KEY (subject_id)
        REFERENCES subjects(subject_id)
);

INSERT INTO students (student_id, name)
SELECT DISTINCT student_id, name
FROM students_performance;

INSERT INTO subjects (subject_name)
SELECT DISTINCT subject
FROM students_performance;

INSERT INTO performance_records (
    student_id,
    subject_id,
    score,
    date,
    attendance,
    attendance_imputed,
    performance
)
SELECT
    sp.student_id,
    s.subject_id,
    sp.score,
    sp.date,
    sp.attendance,
    sp.attendance_imputed,
    sp.performance
FROM students_performance sp
JOIN subjects s
    ON sp.subject = s.subject_name;

-- A view that joins the 3 tables back into one flat table (handy for reports and the dashboard)
CREATE OR REPLACE VIEW v_student_performance AS
SELECT
    pr.record_id,
    pr.student_id,
    st.name,
    su.subject_name AS subject,
    pr.score,
    pr.date,
    pr.attendance,
    pr.attendance_imputed,
    pr.performance
FROM performance_records pr
JOIN students st ON st.student_id = pr.student_id
JOIN subjects su ON su.subject_id = pr.subject_id;

-- Checks
SELECT COUNT(*) AS total_students
FROM students;

SELECT COUNT(*) AS total_subjects
FROM subjects;

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT student_id) AS total_students,
    COUNT(DISTINCT subject_id) AS total_subjects,
    ROUND(AVG(score), 2) AS average_score
FROM performance_records;
