"""Plain-Python pipeline steps used by the Airflow DAG (airflow_dag.py).

They live in a separate module so they can be run and tested without Airflow:
    python airflow/pipeline_tasks.py          # runs the whole pipeline once, in order
Every step calls one of the project scripts with the current Python interpreter, so the DAG
runs exactly the same code as the manual "Run order" in the README.
"""
import sqlite3
import subprocess
import sys
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent.parent

SCRIPTS = {
    "clean_data": "Data_cleaning/clean_data.py",
    "build_database": "Sql/build_database.py",
    "run_sql_queries": "Sql/run_queries.py",
    "run_analysis": "DEPI_Data_Analysis_Deliverables/analysis.py",
    "build_charts": "Visualizations/visualization.py",
}


def run_script(step, project_dir=PROJECT_DIR):
    """Run one project script; raise (so Airflow marks the task failed) if it exits with an error."""
    script = Path(project_dir) / SCRIPTS[step]
    result = subprocess.run([sys.executable, str(script)], cwd=str(project_dir),
                            capture_output=True, text=True)
    print(result.stdout)
    if result.returncode != 0:
        print(result.stderr)
        raise RuntimeError(f"Step '{step}' failed with exit code {result.returncode}")


def validate_outputs(project_dir=PROJECT_DIR):
    """Final data-quality gate: the CSV, the database and the analysis KPIs must agree."""
    project_dir = Path(project_dir)
    clean = pd.read_csv(project_dir / "Data_cleaning" / "students_performance_clean.csv")
    if clean.isna().any().any():
        raise ValueError("Cleaned CSV still contains null values")
    if not clean["score"].between(0, 100).all() or not clean["attendance"].between(0, 100).all():
        raise ValueError("Score or attendance outside 0-100")
    if clean.duplicated(["student_id", "subject", "date"]).any():
        raise ValueError("Duplicate student/subject/date records found")

    with sqlite3.connect(project_dir / "Sql" / "student_performance.db") as conn:
        db_rows = conn.execute("SELECT COUNT(*) FROM v_student_performance").fetchone()[0]
    if db_rows != len(clean):
        raise ValueError(f"Database has {db_rows} rows but the cleaned CSV has {len(clean)}")

    kpis = pd.read_csv(project_dir / "DEPI_Data_Analysis_Deliverables" / "insights" / "kpi_summary.csv")
    total = int(kpis.loc[kpis["kpi"] == "Total records", "value"].iloc[0])
    if total != len(clean):
        raise ValueError(f"Analysis KPI says {total} records but the cleaned CSV has {len(clean)}")
    print(f"Validation passed: {len(clean):,} records agree in CSV, database and analysis.")
    return len(clean)


def run_all(project_dir=PROJECT_DIR):
    for step in SCRIPTS:
        run_script(step, project_dir)
    return validate_outputs(project_dir)


if __name__ == "__main__":
    run_all()
