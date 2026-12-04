"""Student Performance Dashboard

Run from anywhere:  streamlit run Streamlit/app.py
Data source: Sql/student_performance.db (view v_student_performance) if it exists,
otherwise Data_cleaning/students_performance_clean.csv.
Each row is one student-subject-date RECORD, so "Total Records" counts rows and
"Total Students" counts unique student_id values.
"""

import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

# -------------------- Settings --------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "Sql" / "student_performance.db"
DB_VIEW = "v_student_performance"
CSV_PATH = PROJECT_DIR / "Data_cleaning" / "students_performance_clean.csv"

LEVEL_ORDER = ["Low", "Medium", "High"]

# -------------------- Page Setup --------------------

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)


# -------------------- Load Data --------------------

@st.cache_data
def load_data():
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql(f"SELECT * FROM {DB_VIEW}", conn)
        source = "SQLite database"
    elif CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH)
        source = "cleaned CSV"
    else:
        raise FileNotFoundError(
            f"Could not find {DB_PATH} or {CSV_PATH}. "
            "Run the cleaning notebook first (and optionally Sql/build_database.py)."
        )

    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["attendance"] = pd.to_numeric(df["attendance"], errors="coerce")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    if "attendance_imputed" not in df.columns:
        df["attendance_imputed"] = 0
    return df, source


try:
    df, data_source = load_data()

except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()


# -------------------- Check Columns --------------------

required_columns = [
    "student_id",
    "name",
    "subject",
    "score",
    "date",
    "attendance",
    "performance"
]

missing = [col for col in required_columns if col not in df.columns]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()


# -------------------- Sidebar Filters --------------------

st.sidebar.header("Dashboard Filters")

all_subjects = sorted(df["subject"].dropna().unique())
subjects = st.sidebar.multiselect("Select Subjects", all_subjects, default=all_subjects)

all_levels = [lvl for lvl in LEVEL_ORDER if lvl in set(df["performance"])]
categories = st.sidebar.multiselect("Performance Level", all_levels, default=all_levels)

score_min = float(df["score"].min())
score_max = float(df["score"].max())

score_range = st.sidebar.slider(
    "Score Range",
    min_value=score_min,
    max_value=score_max,
    value=(score_min, score_max)
)

only_observed = st.sidebar.checkbox(
    "Attendance charts: original values only",
    value=True,
    help="About 5% of attendance values were missing and filled with the median during cleaning. "
         "Tick this to leave them out of the attendance charts and the correlation."
)


# -------------------- Apply Filters --------------------

mask = (
    df["subject"].isin(subjects)
    & df["performance"].isin(categories)
    & df["score"].between(*score_range)
)

view = df[mask]
att_view = view[view["attendance_imputed"] == 0] if only_observed else view


# -------------------- Dashboard Header --------------------

st.title("🎓 Student Performance Dashboard")

st.caption(
    f"Analyzing student performance, scores and attendance  |  data source: {data_source}"
)


# -------------------- KPIs --------------------

st.subheader("Key Performance Indicators")

m1, m2, m3, m4 = st.columns(4)

m1.metric("Total Students", view["student_id"].nunique())
m2.metric("Total Records", len(view))
m3.metric("Average Score", f"{view['score'].mean():.2f}" if not view.empty else "-")
m4.metric(
    "Average Attendance (%)",
    f"{att_view['attendance'].mean():.2f}" if not att_view.empty else "-"
)


# -------------------- Tabs --------------------

tab1, tab2, tab3 = st.tabs(["Overview", "Relationships", "Data"])


# -------------------- Overview --------------------

with tab1:

    left, right = st.columns(2)

    with left:
        st.subheader("Records per Performance Level")
        counts = view["performance"].value_counts().reindex(LEVEL_ORDER).dropna()
        st.bar_chart(counts)

    with right:
        # Average score per level would be circular (the level is built from the score),
        # so we show attendance per level instead.
        st.subheader("Average Attendance by Performance Level")
        avg_att = att_view.groupby("performance")["attendance"].mean().reindex(LEVEL_ORDER).dropna()
        st.bar_chart(avg_att)

    st.subheader("Average Score by Subject")
    st.bar_chart(view.groupby("subject")["score"].mean().sort_values())


# -------------------- Relationships --------------------

with tab2:

    st.subheader("Attendance vs Score")

    st.scatter_chart(att_view, x="attendance", y="score", color="performance")

    if len(att_view) > 1:
        correlation = att_view[["attendance", "score"]].corr().iloc[0, 1]
        st.write(f"Correlation (Pearson): {correlation:.2f}")
        st.caption("A weak/moderate correlation is an association, not proof that attendance causes higher scores.")
    else:
        st.write("Not enough data to calculate correlation.")


# -------------------- Data --------------------

with tab3:

    st.subheader("Filtered Student Data")

    st.dataframe(view)

    csv = view.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Data",
        data=csv,
        file_name="students_filtered.csv",
        mime="text/csv"
    )


# -------------------- Footer --------------------

st.divider()

st.caption("Student Performance Dashboard | DEPI Graduation Project")
