# 1. Project Planning & Management

**Project:** Student Performance Dashboard  **Track:** Data Engineering (DEPI)  
**Deliverable type:** group graduation project (6 team members)

> Names are left as `[Name]` placeholders. Replace them with the real team members before submitting.

## 1.1 Project Proposal

**Overview.** The project builds an end-to-end data pipeline that collects, cleans, stores, analyzes and visualizes student academic performance, and presents the result as an interactive dashboard that can be refreshed automatically and deployed online.

**Objectives**
1. Clean a messy raw student CSV (mixed date formats, typos in subject names, missing values, duplicates) into a reliable dataset.
2. Store the data in a normalized SQL database and answer business questions with SQL.
3. Find patterns in scores and attendance and report them with charts.
4. Give teachers and administrators an interactive Streamlit dashboard.
5. Automate the pipeline with Apache Airflow and prepare deployment (Hugging Face Space / Docker).

**Scope**

| In scope | Out of scope |
|---|---|
| Raw CSV with student_id, name, subject, score, date, attendance (10,350 rows) | Real-time data entry or a live student information system |
| Python/pandas cleaning, SQLite database and MySQL scripts, ER diagram | Predictive / machine-learning models |
| KPIs, trends, correlation, charts, Streamlit dashboard | User accounts and login |
| Airflow DAG, Docker and Hugging Face deployment files, tests, documentation | Any claim that attendance *causes* higher scores (the analysis is descriptive) |

## 1.2 Project Plan

![Gantt chart](diagrams/gantt_chart.png)

The bars are the planned schedule aligned to the DEPI deadlines (planning and requirements 16 Oct 2026, design 6 Nov 2026, implementation 30 Nov 2026, final presentation, testing and reports 4 Dec 2026). Adjust the individual bars if your real dates differ.

**Milestones and deliverables**

| Milestone | Deliverables | Owner | Planned finish |
|---|---|---|---|
| M0 Planning, requirements, design | Proposal, plan, requirements, ERD and diagrams | Whole team / Person 2 (ERD) | 16 Oct - 6 Nov |
| M1 Data preprocessing | `clean_data.py`, cleaning notebook, `students_performance_clean.csv` | Person 1 | 30 Oct |
| M2 SQL integration | `Full_Table.sql`, `divided_Table_for_erd_Schema.sql`, `queries_sqlite.sql`, `student_performance.db`, ERD, query results | Person 2 | 10 Nov |
| M2b Analysis | `analysis.py`, `analysis.ipynb`, `insights/` | Person 3 | 14 Nov |
| M3 Visualization | `visualization.py`, `visualization.ipynb`, `charts/` | Person 4 | 20 Nov |
| M3 Dashboard | `Streamlit/app.py`, `requirements.txt` | Person 5 | 25 Nov |
| M4 Automation and deployment | `airflow/airflow_dag.py`, `deployment/`, README | Person 6 | 30 Nov |
| M5 Testing, report and presentation | Test plan/results, final report PDF, slides | Whole team | 4 Dec |

**Resource allocation.** 6 students, Python 3.12, free tools only (VS Code / Jupyter, SQLite, MySQL Workbench for the MySQL scripts, ERDPlus, GitHub, Streamlit, Apache Airflow, Hugging Face).

## 1.3 Task Assignment & Roles

Each step builds on the previous one (Person 1 -> 2 -> 3 -> 4 -> 5 -> 6). Every person also has a backup role so no step is blocked.

| # | Member | Main role | Backup role | Key tasks | Deliverables |
|---|---|---|---|---|---|
| 1 | [Name] | Data & Pandas: clean and prepare the CSV | Airflow | Load CSV, remove duplicates, handle missing values, convert dates, categorize performance, save clean data | `clean_data.py`, `milestone1_data_cleaning.ipynb`, `students_performance_clean.csv` |
| 2 | [Name] | SQL & Database | Data issues | Design ERD and schema, create tables, import clean data, write queries (top performers, attendance trends, average scores by month) | `Full_Table.sql`, `divided_Table_for_erd_Schema.sql`, `queries_sqlite.sql`, `analysis_queries.sql`, `build_database.py`, ERD images, `student_performance.db`, `query_results/` |
| 3 | [Name] | Data analysis: find patterns and insights | SQL | KPIs, trends in scores and attendance, correlations, prepare insights | `analysis.py`, `analysis.ipynb`, `insights/` |
| 4 | [Name] | Visualization | Streamlit | Bar, line, heatmap charts that show key relationships | `visualization.py`, `visualization.ipynb`, `charts/` |
| 5 | [Name] | Streamlit dashboard | Visualization | Connect to the database, build pages, filters and metrics, make it responsive | `Streamlit/app.py`, `requirements.txt` |
| 6 | [Name] | Airflow + deployment | GitHub / integration | Airflow DAG, Docker / Hugging Face deployment, GitHub repository, test and monitor the pipeline | `airflow/`, `deployment/`, `Dockerfile`, CI workflow, README |

**Team leader:** [Name] (speaks for the team, delivers the files and uploads them to the GitHub repository created by the company).  
**Shared work:** documentation, tests, final report and presentation are split evenly; the leader reviews them.

## 1.4 Risk Assessment & Mitigation Plan

| # | Risk | Likelihood | Impact | Mitigation | Status in this project |
|---|---|---|---|---|---|
| R1 | Raw data is messy (mixed formats, typos, missing values) | High | High | Clean in small, documented steps; keep the raw file untouched; unit-test the cleaning function | Handled: 10,350 raw rows -> 9,147 clean rows, 31 automated tests |
| R2 | Imputed (median-filled) attendance biases the analysis | Medium | Medium | `attendance_imputed` flag; attendance charts and correlations use original values by default | Handled: flag is stored in CSV, database and dashboard |
| R3 | Uneven time coverage (no records in 2025-11 and 2026-01, partial 2026-03) misleads trend charts | High | Medium | Draw only months with data; fixed y-axis; state the limitation in every report | Handled and documented |
| R4 | Team members' work does not fit together | Medium | High | Fixed file names and folders; every script finds its files relative to its own location; one CSV is the single source of truth | Handled: pipeline runs from any folder |
| R5 | Database engine mismatch (MySQL scripts vs SQLite file) | Medium | Medium | Same 3-table design in both; `build_database.py` mirrors the MySQL schema | Handled |
| R6 | Airflow is heavy and hard to install on Windows | High | Medium | Pipeline logic is plain Python (`pipeline_tasks.py`) that runs without Airflow; use WSL2 or Docker for Airflow | Mitigated |
| R7 | Deployment fails (missing files, dependency versions) | Medium | Medium | Minimal deployment requirements; `prepare_space.py` builds a clean Space folder and a test runs the built app | Mitigated |
| R8 | Deadline pressure at the end | High | High | Weekly checkpoints, early integration, documentation written alongside code | Open: final deadline 4 Dec 2026 |
| R9 | Someone is unavailable | Medium | Medium | Backup role for every member | Mitigated |

## 1.5 KPIs (Key Performance Indicators)

**Project success metrics**

| KPI | Target | Result | How measured |
|---|---|---|---|
| Milestones delivered | 4 of 4 | 4 of 4 | Checklist in the final report |
| Automated tests passing | 100% | 31 / 31 | `pytest -v` (`docs/testing/test_results.txt`) |
| Records in CSV = database = analysis | Equal | 9,147 = 9,147 = 9,147 | `validate_outputs()` in the pipeline |
| Missing values left after cleaning | 0 | 0 | `test_clean_csv_has_no_nulls` |
| Dashboard data load time | under 2 s | about 0.03 s (database read) / 1.4 s first full page run | Measured with `AppTest` in the test environment |
| Dashboard filter response | under 1 s | about 0.06 s | Measured with `AppTest` |
| Pipeline run time (all steps) | under 2 min | about 5 s | Timed `python airflow/pipeline_tasks.py` |
| Required deliverables present | 100% | See the completeness table in the final report | Document review |

**Data KPIs the dashboard reports:** total students (1,000), total records (9,147), average score (70.47), average attendance (85.34%).

System uptime and user-adoption rate are not measured here because the dashboard is a student project and has no production traffic yet.
