CREATE DATABASE IF NOT EXISTS student_performance;
USE student_performance;

CREATE TABLE students_performance (
    record_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id VARCHAR(20),
    name VARCHAR(100),
    subject VARCHAR(100),
    score DECIMAL(5,2),
    date DATE,
    attendance DECIMAL(5,2),
    attendance_imputed TINYINT NOT NULL DEFAULT 0,  -- 1 = attendance was missing and filled with the median
    performance VARCHAR(20)
);

-- Load the cleaned CSV (Data_cleaning/students_performance_clean.csv).
-- Change the path to where the file is on your machine, and use forward slashes.
-- If MySQL blocks LOCAL INFILE, run: SET GLOBAL local_infile = 1;  (or use Workbench's Table Data Import Wizard)
-- LOAD DATA LOCAL INFILE 'C:/path/to/students_performance_clean.csv'
-- INTO TABLE students_performance
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"'
-- LINES TERMINATED BY '\n'
-- IGNORE 1 LINES
-- (student_id, name, subject, score, date, attendance, attendance_imputed, performance);

SELECT COUNT(*) 
FROM students_performance;

SELECT *
FROM students_performance
LIMIT 10;

SELECT
    COUNT(*) AS total_records,
    SUM(student_id IS NULL) AS missing_student_id,
    SUM(name IS NULL) AS missing_name,
    SUM(subject IS NULL) AS missing_subject,
    SUM(score IS NULL) AS missing_score,
    SUM(date IS NULL) AS missing_date,
    SUM(attendance IS NULL) AS missing_attendance,
    SUM(attendance_imputed = 1) AS imputed_attendance,
    SUM(performance IS NULL) AS missing_performance
FROM students_performance;




-- Average score per subject
SELECT
    subject,
    COUNT(*) AS total_records,
    ROUND(AVG(score), 2) AS average_score
FROM students_performance
GROUP BY subject
ORDER BY average_score DESC;

-- Count records (and unique students) in each performance level

-- NOTE: COUNT(*) counts records (student-subject-date rows), not unique students.
SELECT
    performance,
    COUNT(*) AS total_records,
    COUNT(DISTINCT student_id) AS unique_students
FROM students_performance
GROUP BY performance
ORDER BY total_records DESC;



-- Average attendance by performance level
-- (attendance_imputed = 0 keeps only the original attendance values, not the median-filled ones)

SELECT
    performance,
    ROUND(AVG(attendance), 2) AS average_attendance
FROM students_performance
WHERE attendance_imputed = 0
GROUP BY performance
ORDER BY average_attendance DESC;


-- Performance distribution across subjects

SELECT
    subject,
    performance,
    COUNT(*) AS total_records
FROM students_performance
GROUP BY subject, performance
ORDER BY subject, performance;




-- Average score for each performance level(summary for query Performance distribution across subjects)

SELECT
    performance,
    COUNT(*) AS total_records,
    ROUND(AVG(score), 2) AS average_score
FROM students_performance
GROUP BY performance
ORDER BY average_score DESC;



-- Percentage of each performance level

SELECT
    performance,
    COUNT(*) AS total_records,
    ROUND(
        COUNT(*) * 100.0 / (SELECT COUNT(*) FROM students_performance),
        2
    ) AS percentage
FROM students_performance
GROUP BY performance
ORDER BY percentage DESC;



-- Top 10 students by average score

SELECT
    student_id,
    name,
    COUNT(*) AS total_records,
    ROUND(AVG(score), 2) AS average_score
FROM students_performance
GROUP BY student_id, name
ORDER BY average_score DESC
LIMIT 10;



-- Bottom 10 students by average score

SELECT
    student_id,
    name,
    COUNT(*) AS total_records,
    ROUND(AVG(score), 2) AS average_score
FROM students_performance
GROUP BY student_id, name
ORDER BY average_score ASC
LIMIT 10;



-- General statistics about student performance

SELECT
    COUNT(*) AS total_records,
    COUNT(DISTINCT student_id) AS total_students,
    ROUND(AVG(score), 2) AS average_score,
    MAX(score) AS highest_score,
    MIN(score) AS lowest_score,
    ROUND(AVG(attendance), 2) AS average_attendance
FROM students_performance;



SELECT
    student_id,
    COUNT(DISTINCT name) AS names_count
FROM students_performance
GROUP BY student_id
HAVING COUNT(DISTINCT name) > 1;

