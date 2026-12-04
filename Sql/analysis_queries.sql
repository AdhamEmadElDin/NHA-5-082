-- Student Performance Dashboard: supplementary analysis queries
-- MySQL 8+. Run after importing Data_cleaning/students_performance_clean.csv into students_performance (see Full_Table.sql).
-- Each row represents a student-subject-date record. Use COUNT(DISTINCT student_id)
-- when the question asks for unique students, not COUNT(*).

USE student_performance;

-- 1) Core KPIs (record count and unique student count are intentionally separate)
SELECT COUNT(*) AS total_records,
       COUNT(DISTINCT student_id) AS unique_students,
       COUNT(DISTINCT subject) AS unique_subjects,
       ROUND(AVG(score), 2) AS average_score,
       ROUND(AVG(attendance), 2) AS average_attendance_pct,
       MIN(date) AS first_record_date,
       MAX(date) AS last_record_date
FROM students_performance;

-- 2) Performance distribution
SELECT performance, COUNT(*) AS total_records,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM students_performance), 2) AS percentage
FROM students_performance
GROUP BY performance
ORDER BY FIELD(performance, 'High', 'Medium', 'Low');

-- 3) Subject-level outcomes
SELECT subject, COUNT(*) AS records,
       ROUND(AVG(score), 2) AS average_score,
       ROUND(AVG(attendance), 2) AS average_attendance,
       ROUND(100.0 * SUM(performance = 'High') / COUNT(*), 2) AS high_pct,
       ROUND(100.0 * SUM(performance = 'Low') / COUNT(*), 2) AS low_pct
FROM students_performance
GROUP BY subject
ORDER BY average_score DESC;

-- 4) Attendance and score by performance band
SELECT performance, COUNT(*) AS records,
       ROUND(AVG(score), 2) AS average_score,
       ROUND(AVG(attendance), 2) AS average_attendance
FROM students_performance
GROUP BY performance
ORDER BY average_score DESC;

-- 5) Monthly trends (only months that have records appear)
SELECT DATE_FORMAT(date, '%Y-%m') AS month,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS average_score,
       ROUND(AVG(attendance), 2) AS average_attendance
FROM students_performance
GROUP BY DATE_FORMAT(date, '%Y-%m')
ORDER BY month;

-- 6) Student-level averages (each student has equal weight in this output)
SELECT student_id, MAX(name) AS name,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS average_score,
       ROUND(AVG(attendance), 2) AS average_attendance
FROM students_performance
GROUP BY student_id
ORDER BY average_score DESC;

-- 7) Pearson correlation between attendance and score.
-- This is calculated from aggregate sums to avoid relying on a non-portable CORR() function.
SELECT ROUND(
  (COUNT(*) * SUM(score * attendance) - SUM(score) * SUM(attendance)) /
  NULLIF(SQRT((COUNT(*) * SUM(score * score) - POW(SUM(score), 2)) *
              (COUNT(*) * SUM(attendance * attendance) - POW(SUM(attendance), 2))), 0),
  4
) AS pearson_attendance_score
FROM students_performance;

-- 7b) Same correlation using ONLY original attendance values (excludes the median-filled rows)
SELECT ROUND(
  (COUNT(*) * SUM(score * attendance) - SUM(score) * SUM(attendance)) /
  NULLIF(SQRT((COUNT(*) * SUM(score * score) - POW(SUM(score), 2)) *
              (COUNT(*) * SUM(attendance * attendance) - POW(SUM(attendance), 2))), 0),
  4
) AS pearson_attendance_score_observed_only
FROM students_performance
WHERE attendance_imputed = 0;

-- 8) Check students whose records contain inconsistent names
SELECT student_id, COUNT(DISTINCT name) AS distinct_names
FROM students_performance
GROUP BY student_id
HAVING COUNT(DISTINCT name) > 1;

-- 9) Top performers by subject: top 3 students per subject by average score (MySQL 8+, window function)
SELECT subject, `rank`, student_id, name, avg_score, records
FROM (
    SELECT subject, student_id, name,
           ROUND(AVG(score), 2) AS avg_score,
           COUNT(*) AS records,
           ROW_NUMBER() OVER (PARTITION BY subject ORDER BY AVG(score) DESC, COUNT(*) DESC, student_id) AS `rank`
    FROM v_student_performance
    GROUP BY subject, student_id, name
) ranked
WHERE `rank` <= 3
ORDER BY subject, `rank`;

-- 10) Attendance trend by month (original attendance values only)
SELECT DATE_FORMAT(date, '%Y-%m') AS month,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY DATE_FORMAT(date, '%Y-%m')
ORDER BY month;

-- 11) Students at risk: at least 3 records, average score < 60 and average attendance < 80
SELECT student_id, name, COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score, ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
GROUP BY student_id, name
HAVING COUNT(*) >= 3 AND AVG(score) < 60 AND AVG(attendance) < 80
ORDER BY avg_score ASC;
