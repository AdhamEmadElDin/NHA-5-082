"""Airflow DAG: Student Performance Dashboard pipeline (Person 6 - Airflow + Deployment).

Flow:   clean_data -> build_database -> [run_sql_queries, run_analysis, build_charts] -> validate_outputs

Setup (Airflow 2.x or 3.x):
  1. pip install -r requirements.txt  and  pip install apache-airflow
  2. Copy (or symlink) this folder's airflow_dag.py and pipeline_tasks.py into your Airflow dags folder,
     or set  AIRFLOW__CORE__DAGS_FOLDER=<project>/airflow
  3. Set PROJECT_DIR below via the environment variable SPD_PROJECT_DIR if the DAG file is not inside the project.
  4. airflow dags test student_performance_pipeline 2026-12-01      (one test run)
     airflow dags unpause student_performance_pipeline               (turn on the daily schedule)
The Streamlit dashboard reads the refreshed database / CSV on its next load, so a daily run keeps it current.
"""
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

# The DAG file may be copied elsewhere, so allow the project location to be set explicitly.
PROJECT_DIR = Path(os.environ.get("SPD_PROJECT_DIR", Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(PROJECT_DIR / "airflow"))

import pipeline_tasks as steps  # noqa: E402

try:                                    # Airflow 3.x
    from airflow.sdk import dag, task
except ImportError:                     # Airflow 2.x
    from airflow.decorators import dag, task

default_args = {
    "owner": "student-performance-team",
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
}


@dag(
    dag_id="student_performance_pipeline",
    description="Clean student data, rebuild the SQL database, run queries/analysis/charts and validate.",
    schedule="@daily",
    start_date=datetime(2026, 12, 1),
    catchup=False,
    default_args=default_args,
    tags=["depi", "student-performance"],
)
def student_performance_pipeline():
    @task
    def clean_data():
        steps.run_script("clean_data", PROJECT_DIR)

    @task
    def build_database():
        steps.run_script("build_database", PROJECT_DIR)

    @task
    def run_sql_queries():
        steps.run_script("run_sql_queries", PROJECT_DIR)

    @task
    def run_analysis():
        steps.run_script("run_analysis", PROJECT_DIR)

    @task
    def build_charts():
        steps.run_script("build_charts", PROJECT_DIR)

    @task
    def validate_outputs():
        return steps.validate_outputs(PROJECT_DIR)

    cleaned = clean_data()
    database = build_database()
    queries = run_sql_queries()
    analysis = run_analysis()
    charts = build_charts()
    checked = validate_outputs()

    cleaned >> database >> [queries, analysis, charts] >> checked


student_performance_pipeline()
