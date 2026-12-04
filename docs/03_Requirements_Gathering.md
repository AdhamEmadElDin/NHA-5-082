# 3. Requirements Gathering

## 3.1 Stakeholder Analysis

| Stakeholder | Role | Needs | Influence |
|---|---|---|---|
| Teachers | Main dashboard users | See how each subject and class is performing; spot students with low scores or low attendance; filter by subject | High |
| School administrators | Decision makers | School-wide KPIs, comparison between subjects, download data for reports | High |
| Students | Subject of the data (indirect) | Fair, accurate records; privacy of their data | Medium |
| Data team / analysts (the project team) | Build and maintain the pipeline | Reproducible cleaning, SQL access, trustworthy numbers, automation | High |
| Lecturer / DEPI management | Evaluators | All milestones delivered, clear task split, working demo | High |
| IT / hosting provider | Runs the deployment | Simple, lightweight deployment with few dependencies | Low |

## 3.2 User Stories & Use Cases

**User stories**

| ID | As a... | I want to... | So that... | Priority |
|---|---|---|---|---|
| US1 | Teacher | see average score and attendance for my subject | I know how the class is doing | High |
| US2 | Teacher | filter by subject, performance level and score range | I can focus on the students who need help | High |
| US3 | Administrator | see total students, total records, average score and attendance | I get the school picture in one glance | High |
| US4 | Administrator | compare subjects | I can find the subjects with the lowest results | High |
| US5 | Administrator | download the filtered data as CSV | I can use it in my own reports | Medium |
| US6 | Teacher | see whether attendance and score are related | I can decide whether to focus on attendance | Medium |
| US7 | Data analyst | rerun the whole pipeline with one command or on a schedule | the dashboard always uses fresh data | High |
| US8 | Data analyst | know which attendance values were estimated | I do not mix real and filled values | High |
| US9 | Data analyst | run SQL queries for top performers and attendance trends | I can answer ad-hoc questions | Medium |

**Use cases** (diagram: `diagrams/use_case.png`)

| ID | Use case | Actor | Main flow | Alternative / exception |
|---|---|---|---|---|
| UC1 | View KPIs | Teacher, Administrator | Open the dashboard; KPI cards show students, records, average score, average attendance | Data missing: an error message explains which file to create |
| UC2 | Filter data | Teacher, Administrator | Choose subjects, levels and score range in the sidebar; all KPIs and charts update | Empty selection: KPIs show "-" and charts are empty (no crash) |
| UC3 | Explore charts | Teacher, Administrator | Open the Overview and Relationships tabs | Fewer than 2 rows: correlation is not calculated |
| UC4 | Download filtered data | Administrator | Open the Data tab and click Download | None |
| UC5 | Clean data and build database | Data analyst | Run `clean_data.py`, then `build_database.py` | Raw file missing: script stops with a clear error |
| UC6 | Run SQL queries and analysis | Data analyst | Run `run_queries.py` and `analysis.py`; results are written to files | Database missing: tells the user to build it first |
| UC7 | Generate charts | Data analyst | Run `visualization.py` or the notebook | None |
| UC8 | Run the pipeline automatically | Airflow scheduler | Daily DAG runs UC5 -> UC6/UC7 -> validation | A failed task is retried once and then marked failed |

## 3.3 Functional Requirements

| ID | Requirement | Milestone |
|---|---|---|
| FR1 | Load the raw CSV (student_id, name, subject, score, date, attendance) with pandas | M1 |
| FR2 | Remove duplicates and fix or remove missing values; standardize ids, names and subject spellings | M1 |
| FR3 | Convert dates written in different formats to one format | M1 |
| FR4 | Categorize each record as High (score >= 80), Medium (60-79.99) or Low (< 60) | M1 |
| FR5 | Mark attendance values that were filled with the median (`attendance_imputed`) | M1 |
| FR6 | Save a cleaned dataset ready for SQL import | M1 |
| FR7 | Store the data in a normalized relational schema (Students, Subjects, Performance records) | M2 |
| FR8 | Provide SQL for table creation and for queries: top performers by subject, attendance trends, average scores by month | M2 |
| FR9 | Export query results as CSV and readable tables | M2 |
| FR10 | Calculate KPIs, subject comparison, performance distribution, monthly trend and the attendance-score correlation | M3 |
| FR11 | Produce score-trend charts and an attendance heatmap with matplotlib/seaborn | M3 |
| FR12 | Provide an interactive Streamlit dashboard with KPIs, subject/level/score filters, charts and CSV download | M3 |
| FR13 | Provide an Airflow DAG that runs the full pipeline and validates the results | M4 |
| FR14 | Provide deployment files (Docker, Hugging Face Space build) | M4 |
| FR15 | Provide a final report (PDF), slides and documentation | M4 |

## 3.4 Non-functional Requirements

| Category | Requirement | How it is met / checked |
|---|---|---|
| Performance | Dashboard opens in under 2 seconds and filters respond in under 1 second for about 9,000 records | Measured: about 1.4 s first run, about 0.06 s per filter change |
| Reliability | The pipeline gives the same result every time | Test rebuilds everything in a clean copy and compares the output file |
| Data quality | No missing values, scores and attendance between 0 and 100, no duplicate student-subject-date records | Automated tests and `validate_outputs()` |
| Usability | A non-technical user can use the dashboard without training | Sidebar filters, KPI cards, tabs, plain-language captions |
| Portability | Runs on Windows, macOS and Linux with Python 3.10+ | Scripts find files relative to their own location |
| Maintainability | Modular code, comments, one script per milestone, tests, CI workflow | See `docs/05_Implementation.md` |
| Security / privacy | No credentials in the code; the dataset contains names and ids, so a public deployment should use anonymized or synthetic data | Documented in the deployment guide; login is listed as future work |
| Transparency | Show data limitations (estimated attendance, uneven months, correlation is not causation) | Notes in the dashboard, charts and reports |
| Scalability | Works for thousands of rows with SQLite; a larger deployment would move to PostgreSQL/MySQL | The MySQL scripts are included |
