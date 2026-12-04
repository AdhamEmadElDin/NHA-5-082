# 4. System Analysis & Design

## 4.1 Problem Statement & Objectives

**Problem.** Student results and attendance are stored in a raw CSV that is hard to use: dates come in several formats, subject names have typos and abbreviations (53 spellings for 12 subjects), some ids lack the `S` prefix, values contain `%` or decimal commas, 250 rows are exact duplicates, and many cells are missing. Teachers and administrators cannot see how subjects, scores and attendance relate.

**Objectives.** (1) Turn the raw file into a clean dataset; (2) store it in a normalized SQL database; (3) analyze and visualize patterns; (4) provide an interactive dashboard; (5) automate and deploy the pipeline.

**Success criteria.** All four booklet milestones delivered, numbers consistent across CSV / database / analysis / dashboard, all tests passing.

## 4.2 Use Case Diagram & Descriptions

![Use case diagram](diagrams/use_case.png)

Actors: Teacher, School Administrator, Data Team / Analyst, Airflow Scheduler. Use case descriptions are in `03_Requirements_Gathering.md` (section 3.2).

## 4.3 Functional & Non-Functional Requirements

See `03_Requirements_Gathering.md` (FR1-FR15 and the non-functional table). Constraints: free tools only, Python 3.10+, data delivered as one CSV file, SQLite for the runnable database and MySQL scripts for the SQL deliverable.

## 4.4 Software Architecture

**Style:** a staged **data pipeline (ETL -> storage -> analytics -> presentation)**. Each stage is a separate module that reads the output of the previous stage, so stages can be developed by different people and run independently. The dashboard follows a simple 3-layer layout: data access (SQLite view, CSV fallback), logic (filtering, KPIs with pandas), presentation (Streamlit widgets and charts).

![Architecture](diagrams/architecture.png)

![Component diagram](diagrams/component_diagram.png)

| Component | Responsibility | Input | Output |
|---|---|---|---|
| `Data_cleaning/clean_data.py` (+ notebook) | Standardize, validate, deduplicate, categorize | `students_performance.csv` | `students_performance_clean.csv` |
| `Sql/build_database.py` | Create 3 tables + view, import clean data | clean CSV | `student_performance.db` |
| `Sql/queries_sqlite.sql`, `run_queries.py` | Required SQL queries and export | database | `Sql/query_results/*.csv`, `docs/Query_Results.md` |
| `DEPI_Data_Analysis_Deliverables/analysis.py` | KPIs, trends, correlation, insights | clean CSV | `insights/` |
| `Visualizations/visualization.py` | Charts | database (CSV fallback) | `charts/*.png` |
| `Streamlit/app.py` | Interactive dashboard | database (CSV fallback) | web page |
| `airflow/airflow_dag.py`, `pipeline_tasks.py` | Orchestrate and validate | project scripts | scheduled runs |

## 4.5 Database Design & Data Modeling

### ER diagram

![ER diagram (current schema)](diagrams/erd_current.png)

The team's ERDPlus diagrams are kept in `Sql/erdplus.png` (conceptual) and `Sql/erdplus_2.png` (relational). They were drawn before the `attendance_imputed` column was added, so the diagram above is generated from the actual schema; re-export the ERDPlus files if you want them identical.

### Logical and physical schema

| Table | Column | Type (SQLite / MySQL) | Key / constraint |
|---|---|---|---|
| students | student_id | TEXT / VARCHAR(20) | PK |
| students | name | TEXT / VARCHAR(100) | NOT NULL |
| subjects | subject_id | INTEGER AUTOINCREMENT / INT AUTO_INCREMENT | PK |
| subjects | subject_name | TEXT / VARCHAR(100) | UNIQUE, NOT NULL |
| performance_records | record_id | INTEGER / INT | PK |
| performance_records | student_id | TEXT / VARCHAR(20) | FK -> students, NOT NULL |
| performance_records | subject_id | INTEGER / INT | FK -> subjects, NOT NULL |
| performance_records | score | REAL / DECIMAL(5,2) | 0-100 |
| performance_records | date | TEXT / DATE | part of UNIQUE (student_id, subject_id, date) |
| performance_records | attendance | REAL / DECIMAL(5,2) | 0-100 |
| performance_records | attendance_imputed | INTEGER / TINYINT | 1 = median-filled, default 0 |
| performance_records | performance | TEXT / VARCHAR(20) | High / Medium / Low |

A view `v_student_performance` joins the three tables back into one flat table for reports and the dashboard.

### Normalization

* **1NF:** every column holds one value; each record is one student-subject-date row.
* **2NF:** student attributes (name) depend only on `student_id`, and subject attributes only on `subject_id`; they are moved to their own tables, so the name is stored once per student, not once per record.
* **3NF:** no non-key column depends on another non-key column, except `performance`, which is derived from `score` (High >= 80, Medium >= 60, Low < 60). It is kept on purpose for convenience and speed and is documented in the SQL script; it can be dropped and computed in the view if strict 3NF is required.
* A `UNIQUE (student_id, subject_id, date)` constraint stops duplicate records.

## 4.6 Data Flow & System Behavior

### DFD

![DFD level 0](diagrams/dfd_level0.png)

![DFD level 1](diagrams/dfd_level1.png)

### Sequence diagrams

![Dashboard sequence](diagrams/sequence_dashboard.png)

![Pipeline sequence](diagrams/sequence_pipeline.png)

### Activity diagram

![Activity diagram](diagrams/activity_diagram.png)

### State diagram (life of one data record)

![State diagram](diagrams/state_diagram.png)

### Class diagram

The code base is mostly functions and scripts, so the class diagram shows the three data entities (stored in the database) and the main modules with their public functions.

![Class diagram](diagrams/class_diagram.png)

## 4.7 UI/UX Design & Prototyping

### Wireframe

![Dashboard wireframe](diagrams/wireframe_dashboard.png)

The final dashboard follows this layout: filters on the left, four KPI cards on top, then three tabs (Overview, Relationships, Data). Real screenshots of the running dashboard are in `docs/screenshots/`.

![Dashboard overview](screenshots/dashboard_overview.png)

### UI/UX guidelines

| Topic | Guideline |
|---|---|
| Layout | Wide layout; filters in the sidebar, results in the main area; most important numbers (KPIs) first |
| Color | Streamlit default light theme with deep blue (`#1F4E9E`) as primary colour; performance-level charts currently sort alphabetically (High, Low, Medium) - ordering them Low, Medium, High is a possible improvement |
| Typography | Streamlit default sans-serif; titles for sections, captions for explanations and limits |
| Interaction | Every filter updates all numbers and charts; empty selections show "-" instead of an error |
| Accessibility | High-contrast text, charts always have titles and axis labels, no meaning carried by colour alone (levels are also named), keyboard-usable widgets |
| Honesty | Notes explain median-filled attendance, uneven months, and that correlation is not causation |

## 4.8 System Deployment & Integration

**Technology stack**

| Layer | Technology |
|---|---|
| Language | Python 3.12 |
| Data processing | pandas |
| Database | SQLite (runnable file) and MySQL 8 scripts |
| Visualization | Matplotlib, Seaborn |
| Dashboard (frontend and backend in one) | Streamlit |
| Orchestration | Apache Airflow |
| Packaging / hosting | Docker, Hugging Face Spaces |
| Testing / CI | pytest, Streamlit AppTest, GitHub Actions |
| Version control | GitHub |

![Deployment diagram](diagrams/deployment_diagram.png)

## 4.9 Additional Deliverables

* **API documentation:** the system has no REST API; the dashboard talks to the database directly. Not applicable.
* **Testing & validation:** `06_Testing_and_QA.md`.
* **Deployment strategy:** `../deployment/DEPLOYMENT.md` (Hugging Face Space, Docker, Airflow, scaling notes).
