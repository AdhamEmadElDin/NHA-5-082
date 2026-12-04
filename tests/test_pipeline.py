"""Automated tests for the Student Performance Dashboard (run: pytest -v from the project root)."""
import ast
import shutil
import sqlite3
from pathlib import Path

import pandas as pd
import pytest

import clean_data
import analysis
import pipeline_tasks
import run_queries

PROJECT = Path(__file__).resolve().parent.parent
CLEAN_CSV = PROJECT / "Data_cleaning" / "students_performance_clean.csv"
RAW_CSV = PROJECT / "Data_cleaning" / "students_performance.csv"
DB = PROJECT / "Sql" / "student_performance.db"


@pytest.fixture(scope="module")
def clean_df():
    return pd.read_csv(CLEAN_CSV)


# ---------------- Milestone 1: data cleaning ----------------

def test_clean_csv_has_expected_columns(clean_df):
    assert list(clean_df.columns) == ["student_id", "name", "subject", "score", "date",
                                      "attendance", "attendance_imputed", "performance"]

def test_clean_csv_has_no_nulls(clean_df):
    assert clean_df.isna().sum().sum() == 0

def test_scores_and_attendance_in_range(clean_df):
    assert clean_df["score"].between(0, 100).all()
    assert clean_df["attendance"].between(0, 100).all()

def test_no_duplicate_student_subject_date(clean_df):
    assert not clean_df.duplicated(["student_id", "subject", "date"]).any()

def test_student_ids_have_s_prefix(clean_df):
    assert clean_df["student_id"].str.match(r"^S\d+$").all()

def test_twelve_standard_subjects(clean_df):
    assert clean_df["subject"].nunique() == 12

def test_performance_bands_match_scores(clean_df):
    expected = clean_df["score"].apply(clean_data.categorize)
    assert (expected == clean_df["performance"]).all()

def test_band_boundaries():
    assert clean_data.categorize(80) == "High"
    assert clean_data.categorize(79.99) == "Medium"
    assert clean_data.categorize(60) == "Medium"
    assert clean_data.categorize(59.9) == "Low"

def test_clean_handles_messy_rows():
    raw = pd.DataFrame({
        "student_id": ["2024259", " s2023001 ", "S2023001", "S2023001", "S2023002"],
        "name": ["rana  mahmoud", "ali hassan", "ALI HASSAN", "ALI HASSAN", "Mona Said"],
        "subject": ["Maths", "physics", "Physics", "Physics", "Biology"],
        "score": ["53,5%", "80", "80", "80", "abc"],
        "date": ["01 Apr 2026", "21/12/2025", "2025-12-21", "2025-12-21", "2026-01-05"],
        "attendance": ["0.85", "90%", "90", "90", "NA"],
    })
    out = clean_data.clean(raw, verbose=False)
    assert "S2024259" in set(out["student_id"])             # missing S prefix added
    assert set(out["subject"]) == {"Mathematics", "Physics"}  # typos standardised
    assert (out["subject"] == "Physics").sum() == 1           # duplicate removed
    assert out.loc[out["student_id"] == "S2024259", "score"].iloc[0] == 53.5   # '%' and ',' handled
    assert out.loc[out["student_id"] == "S2024259", "attendance"].iloc[0] == 85.0  # fraction -> percent
    assert "S2023002" not in set(out["student_id"])           # non-numeric score row dropped

def test_cleaning_script_reproduces_committed_csv(clean_df):
    rebuilt = clean_data.clean(pd.read_csv(RAW_CSV, dtype=str), verbose=False)
    rebuilt["date"] = rebuilt["date"].astype(str)
    pd.testing.assert_frame_equal(rebuilt.reset_index(drop=True), clean_df.astype(rebuilt.dtypes.to_dict()),
                                  check_dtype=False)


# ---------------- Milestone 2: SQL ----------------

def test_database_table_counts(clean_df):
    with sqlite3.connect(DB) as c:
        assert c.execute("SELECT COUNT(*) FROM students").fetchone()[0] == clean_df["student_id"].nunique()
        assert c.execute("SELECT COUNT(*) FROM subjects").fetchone()[0] == clean_df["subject"].nunique()
        assert c.execute("SELECT COUNT(*) FROM performance_records").fetchone()[0] == len(clean_df)

def test_view_matches_csv(clean_df):
    with sqlite3.connect(DB) as c:
        view = pd.read_sql("SELECT * FROM v_student_performance", c)
    assert len(view) == len(clean_df)
    assert view["score"].sum() == pytest.approx(clean_df["score"].sum())

def test_no_orphan_foreign_keys():
    with sqlite3.connect(DB) as c:
        assert c.execute("""SELECT COUNT(*) FROM performance_records pr
                            LEFT JOIN students s ON s.student_id = pr.student_id
                            LEFT JOIN subjects su ON su.subject_id = pr.subject_id
                            WHERE s.student_id IS NULL OR su.subject_id IS NULL""").fetchone()[0] == 0

def test_unique_constraint_blocks_duplicate_record(tmp_path):
    copy = tmp_path / "db.sqlite"
    shutil.copy(DB, copy)
    with sqlite3.connect(copy) as c:
        row = c.execute("SELECT student_id, subject_id, date FROM performance_records LIMIT 1").fetchone()
        with pytest.raises(sqlite3.IntegrityError):
            c.execute("INSERT INTO performance_records (student_id, subject_id, score, date, attendance, performance) "
                      "VALUES (?, ?, 50, ?, 80, 'Low')", (row[0], row[1], row[2]))

def _run_named_query(name):
    queries = run_queries.parse_queries((PROJECT / "Sql" / "queries_sqlite.sql").read_text(encoding="utf-8"))
    with sqlite3.connect(DB) as c:
        return pd.read_sql(queries[name][1], c)

def test_top_performers_by_subject_returns_top3_per_subject():
    df = _run_named_query("top_performers_by_subject")
    assert df["subject"].nunique() == 12
    assert df.groupby("subject").size().max() == 3
    assert set(df["rank"]) == {1, 2, 3}
    for _, g in df.groupby("subject"):
        assert g.sort_values("rank")["avg_score"].is_monotonic_decreasing

def test_attendance_trend_has_only_months_with_data():
    df = _run_named_query("attendance_trend_by_month")
    assert list(df["month"]) == ["2025-10", "2025-12", "2026-02", "2026-03", "2026-04"]
    assert df["avg_attendance"].between(0, 100).all()

def test_average_score_by_month_matches_pandas(clean_df):
    sql = _run_named_query("average_score_by_month").set_index("month")["avg_score"]
    pdm = clean_df.assign(month=clean_df["date"].str[:7]).groupby("month")["score"].mean().round(2)
    pd.testing.assert_series_equal(sql, pdm, check_names=False)


# ---------------- Milestone 3/4: analysis outputs ----------------

def test_kpi_summary_matches_clean_data(clean_df):
    k = pd.read_csv(PROJECT / "DEPI_Data_Analysis_Deliverables" / "insights" / "kpi_summary.csv").set_index("kpi")["value"]
    assert int(k["Total records"]) == len(clean_df)
    assert int(k["Unique students"]) == clean_df["student_id"].nunique()
    assert float(k["Average score"]) == pytest.approx(clean_df["score"].mean(), abs=0.01)

@pytest.mark.parametrize("r,label", [(0.05, "very weak positive"), (0.18, "weak positive"),
                                     (-0.5, "moderate negative"), (0.9, "strong positive")])
def test_correlation_labels(r, label):
    assert analysis.describe_corr(r) == label

def test_all_expected_charts_exist():
    charts = {p.stem for p in (PROJECT / "Visualizations" / "charts").glob("*.png")}
    assert {"score_trend", "attendance_heatmap", "avg_score_by_subject", "correlation_heatmap"} <= charts


# ---------------- Automation ----------------

def test_validate_outputs_passes():
    assert pipeline_tasks.validate_outputs(PROJECT) == 9147

def test_dag_file_defines_expected_tasks():
    tree = ast.parse((PROJECT / "airflow" / "airflow_dag.py").read_text(encoding="utf-8"))
    funcs = {n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    assert {"clean_data", "build_database", "run_sql_queries", "run_analysis",
            "build_charts", "validate_outputs"} <= funcs
    assert "student_performance_pipeline" in (PROJECT / "airflow" / "airflow_dag.py").read_text(encoding="utf-8")

def test_full_pipeline_reproduces_results_in_a_clean_copy(tmp_path, clean_df):
    work = tmp_path / "proj"
    shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns(".git", "__pycache__", "hf_space_build",
                                                                  "students_performance_clean.csv", "*.db"))
    assert pipeline_tasks.run_all(work) == len(clean_df)
    rebuilt = pd.read_csv(work / "Data_cleaning" / "students_performance_clean.csv")
    pd.testing.assert_frame_equal(rebuilt, clean_df)
