-- Milestone 2 queries (SQLite version, runs on student_performance.db)
-- Run all of them and export the results with:  python Sql/run_queries.py
-- Each query starts with a "-- name:" line; the runner saves one CSV per name in Sql/query_results/.
-- Source view: v_student_performance (students + subjects + performance_records joined).
-- attendance_imputed = 1 marks median-filled attendance values; trend queries use only original values.

-- name: top_performers_by_subject
-- Top 3 students in every subject, ranked by their average score in that subject.
SELECT subject, rank, student_id, name, avg_score, records
FROM (
    SELECT subject, student_id, name,
           ROUND(AVG(score), 2) AS avg_score,
           COUNT(*) AS records,
           ROW_NUMBER() OVER (PARTITION BY subject ORDER BY AVG(score) DESC, COUNT(*) DESC, student_id) AS rank
    FROM v_student_performance
    GROUP BY subject, student_id, name
)
WHERE rank <= 3
ORDER BY subject, rank;

-- name: attendance_trend_by_month
-- Attendance trend: average attendance per month (original values only).
SELECT strftime('%Y-%m', date) AS month,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY month
ORDER BY month;

-- name: attendance_trend_by_subject
-- Attendance by subject (original values only), highest first.
SELECT subject,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY subject
ORDER BY avg_attendance DESC;

-- name: average_score_by_month
-- Average score per month (only months that have records appear).
SELECT strftime('%Y-%m', date) AS month,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score
FROM v_student_performance
GROUP BY month
ORDER BY month;

-- name: average_score_by_subject
SELECT subject,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
GROUP BY subject
ORDER BY avg_score DESC;

-- name: performance_distribution
SELECT performance,
       COUNT(*) AS records,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM v_student_performance), 2) AS percentage
FROM v_student_performance
GROUP BY performance
ORDER BY CASE performance WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;

-- name: attendance_by_performance_level
-- Average attendance per performance level (original values only).
SELECT performance,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY performance
ORDER BY CASE performance WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;

-- name: students_at_risk
-- Students with at least 3 records, an average score below 60 and average attendance below 80.
SELECT student_id, name,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
GROUP BY student_id, name
HAVING COUNT(*) >= 3 AND AVG(score) < 60 AND AVG(attendance) < 80
ORDER BY avg_score ASC;
