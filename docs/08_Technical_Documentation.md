# 8. Technical Documentation

## 8.1 System architecture
See `04_System_Analysis_and_Design.md` (architecture, component and deployment diagrams).

## 8.2 Folder structure

```
Student_Performance_Dashboard/
├── Data_cleaning/       clean_data.py, milestone1_data_cleaning.ipynb, raw + clean CSV
├── Sql/                 MySQL scripts, SQLite build script, queries_sqlite.sql, run_queries.py, ERD images, student_performance.db
├── DEPI_Data_Analysis_Deliverables/   analysis.py, analysis.ipynb, insights/
├── Visualizations/      visualization.py, visualization.ipynb, charts/
├── Streamlit/           app.py (dashboard)
├── airflow/             airflow_dag.py, pipeline_tasks.py
├── deployment/          DEPLOYMENT.md, Hugging Face build script, deploy requirements
├── tests/               pytest tests
├── docs/                all project documents and diagrams
├── Dockerfile, docker-compose.yml, requirements*.txt, .github/workflows/ci.yml
```

## 8.3 Data dictionary (clean dataset: 9,147 rows)

| Column | Type | Meaning |
|---|---|---|
| student_id | text | Unique student id, format `S` + digits (1,000 students) |
| name | text | Student name (one name per id) |
| subject | text | One of 12 standard subjects |
| score | number | 0-100 |
| date | date | `YYYY-MM-DD`, from 2025-10-12 to 2026-04-13 |
| attendance | number | Attendance percentage, 0-100 |
| attendance_imputed | 0/1 | 1 = attendance was missing and filled with the median (512 rows, 5.6%) |
| performance | text | High (>= 80), Medium (60-79.99), Low (< 60) |

## 8.4 Cleaning rules (raw 10,350 rows -> clean 9,147 rows)

1. Placeholders (`-`, `?`, `NA`, `n/a`, `none`, `absent`, empty) become real nulls.
2. `student_id`: trimmed, upper-cased, `S` added when missing; rows without an id are dropped.
3. `name`: spaces and capitalization fixed; the most common name per id is used; rows with no name for that id are dropped.
4. `subject`: 53 spellings mapped to 12 standard names.
5. `score`: remove `%`, comma to dot, numeric; values outside 0-100 become missing and the row is dropped (the score is never invented).
6. `attendance`: same text fixes; values between 0 and 1 are fractions and become percentages; impossible values become missing; missing values are filled with the median and flagged in `attendance_imputed`.
7. `date`: seven formats are tried in turn; rows with unparseable dates are dropped.
8. Duplicates: exact duplicates first, then one row per student-subject-date (first in the file wins).
9. `performance` band assigned from the score.

## 8.5 Key results (from `insights/`)

* 9,147 records, 1,000 students, 12 subjects; average score 70.47; average attendance 85.34%.
* Performance mix: Medium 54.40%, High 24.22%, Low 21.38%.
* Highest subject average: History 74.87; lowest: Physics 65.78 (gap 9.09 points). Physics, Mathematics and Statistics have the largest share of Low records (34.7%, 33.1%, 31.0%).
* Attendance by level (original values): High 87.76%, Medium 85.28%, Low 82.52%.
* Pearson correlation attendance-score: 0.180 (all records), 0.186 (original attendance only): weak positive, not causal.
* Monthly average score is stable (70.18 to 70.78); November 2025 and January 2026 have no records.

## 8.6 Database
Schema, keys and normalization: `04_System_Analysis_and_Design.md` section 4.5. Scripts: `Sql/`. All query results: `docs/Query_Results.md`.

## 8.7 API documentation
The system has no REST API. The only interfaces are the command-line scripts (each prints what it does and exits with an error code on failure) and the Streamlit web page.

## 8.8 Configuration
No configuration files or secrets are needed. File locations are derived from each script's own location. Optional: `SPD_PROJECT_DIR` (environment variable) tells the Airflow DAG where the project is if the DAG file is copied elsewhere; `.streamlit/config.toml` sets the dashboard theme.
