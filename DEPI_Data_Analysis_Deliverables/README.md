# DEPI Student Performance — Data Analysis Deliverables

## Contents
- `analysis.py`: reusable pandas analysis script.
- `analysis.ipynb`: notebook walkthrough (already executed).
- `insights/`: KPI, subject, performance, attendance, correlation, monthly and student summaries, charts, and `executive_summary.md`.
- `sql/analysis_queries.sql`: removed. The same queries are now in `../Sql/analysis_queries.sql`.

## Run
From the project root: `pip install -r requirements.txt`, then
`python DEPI_Data_Analysis_Deliverables/analysis.py`
The script reads `Data_cleaning/students_performance_clean.csv` (the only copy of the cleaned data). The notebook expects its working directory to be this folder.

## Data definitions
Each CSV row is a student-subject-date record. Use `COUNT(*)` for records and `COUNT(DISTINCT student_id)` for unique students.
Performance bands (from the cleaning notebook): High >= 80, Medium >= 60 and < 80, Low < 60.
`attendance_imputed = 1` marks rows whose attendance was missing and was filled with the median (512 rows, 5.6%).

## Important caveats
- Attendance averages by performance level use original values only. The all-records average and the all-records correlation include the median-filled values; the observed-only correlation is reported next to it.
- Monthly coverage is uneven (no records in 2025-11 and 2026-01, only 157 in 2026-03). This comes from the raw file, not from cleaning.
- The results are descriptive and do not establish causality.
