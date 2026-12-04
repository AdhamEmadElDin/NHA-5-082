# Student Performance Dashboard

DEPI graduation project (Data Engineering): raw CSV -> cleaning -> SQL -> analysis -> charts -> Streamlit dashboard -> Airflow automation and deployment.

**Live dashboard:** [https://student-performance-dashboard-d0euakbgdjf0hhbe.austriaeast-01.azurewebsites.net/](https://student-performance-dashboard-d0euakbgdjf0hhbe.austriaeast-01.azurewebsites.net/) (Microsoft Azure App Service)

![Dashboard overview](docs/screenshots/dashboard_overview.png)

## Team
- Mohamed Magdy Attia
- Hassan Ahmed Abdo Montasr
- Ali Adel Gaber
- Adham Emad Eldeen
- Zeina Osman Hamad
- Seif Eldeen Mohamed

## Project structure
```
NHA-5-082/
├── Data_cleaning/       clean_data.py + milestone1_data_cleaning.ipynb, raw and cleaned CSV (Milestone 1)
├── Sql/                 MySQL scripts, SQLite build_database.py, queries_sqlite.sql, run_queries.py, ERD, query_results/ (Milestone 2)
├── DEPI_Data_Analysis_Deliverables/   analysis.py, analysis.ipynb, insights/
├── Visualizations/      visualization.py, visualization.ipynb, charts/ (Milestone 3)
├── Streamlit/app.py     the dashboard
├── airflow/             airflow_dag.py + pipeline_tasks.py (automation)
├── deployment/          deployment guide, Hugging Face build script
├── tests/               31 automated tests (pytest)
├── docs/                plan, requirements, design diagrams, testing, manuals, team_documents/ (Milestone 4)
├── Final_Deliverables/  project proposal, final report, presentation
└── Dockerfile, docker-compose.yml, requirements*.txt, .github/workflows/ci.yml
```

## System requirements
Python 3.10+ (tested with 3.12), about 200 MB disk space. Optional: MySQL 8 (for the MySQL scripts), Docker, Apache Airflow (Linux/macOS/WSL2).

## Install
```bash
git clone https://github.com/<your-username>/NHA-5-082.git && cd NHA-5-082
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run
Everything except the dashboard, in one command: `python airflow/pipeline_tasks.py`  
Or step by step (run from the project root; the scripts find their files by their own location):
```bash
python Data_cleaning/clean_data.py                 # or run Data_cleaning/milestone1_data_cleaning.ipynb
python Sql/build_database.py                       # builds Sql/student_performance.db
python Sql/run_queries.py                          # SQL results -> Sql/query_results/ and docs/Query_Results.md
python DEPI_Data_Analysis_Deliverables/analysis.py # insights/
python Visualizations/visualization.py             # charts/
streamlit run Streamlit/app.py                     # http://localhost:8501
```
The dashboard, charts and queries use `Sql/student_performance.db` and fall back to the cleaned CSV when the database does not exist.

## Configuration
No configuration needed. Optional: `SPD_PROJECT_DIR` (Airflow DAG location), `.streamlit/config.toml` (theme).

## Tests
```bash
pip install -r requirements-dev.txt
pytest -v          # 31 tests: cleaning, SQL, analysis, pipeline, dashboard
```

## Airflow and deployment
* Airflow DAG `student_performance_pipeline` (daily): `airflow/airflow_dag.py`, setup in the file header and `deployment/DEPLOYMENT.md`.
* Azure App Service (live deployment): see the link at the top of this README and `deployment/DEPLOYMENT.md`.
* Hugging Face Space: `python deployment/huggingface/prepare_space.py`, then upload `deployment/hf_space_build/`.
* Docker: `docker build -t student-dashboard . && docker run -p 8501:8501 student-dashboard`.

## API documentation
The project has no REST API (the dashboard reads the database directly).

## Data
Clean columns: `student_id, name, subject, score, date, attendance, attendance_imputed, performance` (9,147 records, 1,000 students, 12 subjects). Full data dictionary and cleaning rules: `docs/08_Technical_Documentation.md`.

## Documentation
| Topic | File |
|---|---|
| Planning, roles, risks, KPIs | `docs/01_Planning_and_Management.md` |
| Lecturer review | `docs/02_Lecturer_Review.md` |
| Requirements | `docs/03_Requirements_Gathering.md` |
| Analysis and design (UML, ERD, DFD, wireframes) | `docs/04_System_Analysis_and_Design.md` |
| Implementation, branching, CI | `docs/05_Implementation.md` |
| Testing and bug reports | `docs/06_Testing_and_QA.md` |
| User manual | `docs/07_User_Manual.md` |
| Technical documentation | `docs/08_Technical_Documentation.md` |
| SQL results | `docs/Query_Results.md` |
| Original team documents (timeline, FAQ, infographic) | `docs/team_documents/` |
| Proposal, final report, presentation | `Final_Deliverables/` |
