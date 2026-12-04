# Deployment Guide

Several ways to run the dashboard beyond your own laptop, and one way to schedule the data pipeline.

> Dataset privacy: the data contains student names and ids. For a **public** deployment use anonymized or synthetic data (or keep the Space private).

## A. Hugging Face Space (recommended, free)

1. Create an account at huggingface.co and click **New Space**. Name it, choose **Streamlit** as the SDK, choose Public or Private.
2. Build the upload folder: `python deployment/huggingface/prepare_space.py` (creates `deployment/hf_space_build/`).
3. Upload everything inside `hf_space_build/` to the Space (web "Files" tab -> Add file -> Upload files, or `git push` to the Space repository). Keep the folder structure (`Streamlit/app.py`, `Sql/...`, `Data_cleaning/...`, `README.md`, `requirements.txt`).
4. The Space builds automatically (1-3 minutes). Open the Space URL, test it with checklist UAT7 in `docs/06_Testing_and_QA.md`, and paste the link into the README.
5. To refresh the data: re-run the pipeline, run `prepare_space.py` again and upload the changed database file.

## B. Docker (any server or cloud VM)

```bash
docker build -t student-dashboard .
docker run -p 8501:8501 student-dashboard      # or: docker compose up --build
```
Open http://localhost:8501. The image contains only the dashboard, the database and the cleaned CSV. On a cloud VM, open port 8501 (or put the container behind a reverse proxy with HTTPS).

## C. Streamlit Community Cloud
Push the repository to GitHub, create a new app on share.streamlit.io, set the main file to `Streamlit/app.py` and the requirements file to `deployment/requirements-deploy.txt`.

## D. Microsoft Azure App Service (live deployment)
The project is deployed on Azure App Service: https://student-performance-dashboard-d0euakbgdjf0hhbe.austriaeast-01.azurewebsites.net/

## E. Scheduling with Airflow
1. Install Airflow (Linux/macOS; on Windows use WSL2 or Docker): `pip install -r requirements-airflow.txt`.
2. Point Airflow to the DAG: `export AIRFLOW__CORE__DAGS_FOLDER=/path/to/NHA-5-082/airflow` (or copy `airflow_dag.py` and `pipeline_tasks.py` into your dags folder and set `SPD_PROJECT_DIR`).
3. Test once: `airflow dags test student_performance_pipeline 2026-12-01`.
4. Enable the daily schedule: `airflow dags unpause student_performance_pipeline`.
5. The DAG runs `clean_data -> build_database -> (run_sql_queries, run_analysis, build_charts) -> validate_outputs`. A failing validation fails the run.

## Pipeline monitoring
Airflow UI (task states, logs, retries) plus the final task `validate_outputs`, which checks that the CSV, database and analysis agree on the record count and that no nulls, duplicates or out-of-range values exist.

## Scaling notes
SQLite is fine for a dashboard with a few users. For many users or live data: move to PostgreSQL/MySQL (the MySQL scripts are included), keep `v_student_performance` as the dashboard's only source, and run Airflow on a server.
