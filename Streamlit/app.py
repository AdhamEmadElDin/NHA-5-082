"""Student Performance Dashboard"""

from pathlib import Path

import pandas as pd
import streamlit as st


# -------------------- Settings --------------------

BASE_DIR = Path(__file__).resolve().parent

CSV_PATHS = [
    BASE_DIR / "Data_cleaning" / "students_performance_clean.csv",
    BASE_DIR / "data" / "students_performance_clean.csv",
    BASE_DIR.parent / "DEPI_Data_Analysis_Deliverables" / "data" / "students_performance_clean.csv",
]

# -------------------- Page Setup --------------------

st.set_page_config(
    page_title="Student Performance Dashboard",
    page_icon="🎓",
    layout="wide"
)


# -------------------- Load Data --------------------

@st.cache_data
def load_data():

    csv_path = next(
        (path for path in CSV_PATHS if path.exists()),
        None
    )

    if csv_path is None:
        raise FileNotFoundError(
            "Cleaned CSV file was not found. "
            "Please check the data folder."
        )

    df = pd.read_csv(csv_path)

    df["score"] = pd.to_numeric(df["score"], errors="coerce")
    df["attendance"] = pd.to_numeric(
        df["attendance"], errors="coerce"
    )

    df["date"] = pd.to_datetime(
        df["date"], errors="coerce"
    )

    return df


try:
    df = load_data()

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

missing = [
    col for col in required_columns
    if col not in df.columns
]

if missing:
    st.error(f"Missing columns: {missing}")
    st.stop()


# -------------------- Sidebar Filters --------------------

st.sidebar.header("Dashboard Filters")

subjects = st.sidebar.multiselect(
    "Select Subjects",
    sorted(df["subject"].dropna().unique()),
    default=sorted(df["subject"].dropna().unique())
)

categories = st.sidebar.multiselect(
    "Performance Level",
    sorted(df["performance"].dropna().unique()),
    default=sorted(df["performance"].dropna().unique())
)

score_min = float(df["score"].min())
score_max = float(df["score"].max())

score_range = st.sidebar.slider(
    "Score Range",
    min_value=score_min,
    max_value=score_max,
    value=(score_min, score_max)
)


# -------------------- Apply Filters --------------------

mask = (
    df["subject"].isin(subjects)
    & df["performance"].isin(categories)
    & df["score"].between(*score_range)
)

view = df[mask]


# -------------------- Dashboard Header --------------------

st.title("🎓 Student Performance Dashboard")

st.caption(
    "Analyzing student performance, scores and attendance"
)


# -------------------- KPIs --------------------

st.subheader("Key Performance Indicators")

m1, m2, m3, m4 = st.columns(4)

m1.metric(
    "Total Students",
    view["student_id"].nunique()
)

m2.metric(
    "Total Records",
    len(view)
)

m3.metric(
    "Average Score",
    f"{view['score'].mean():.2f}"
    if not view.empty else "-"
)

m4.metric(
    "Average Attendance",
    f"{view['attendance'].mean():.2f}"
    if not view.empty else "-"
)


# -------------------- Tabs --------------------

tab1, tab2, tab3 = st.tabs([
    "Overview",
    "Relationships",
    "Data"
])


# -------------------- Overview --------------------

with tab1:

    left, right = st.columns(2)

    with left:

        st.subheader("Performance Distribution")

        st.bar_chart(
            view["performance"].value_counts()
        )

    with right:

        st.subheader("Average Score by Performance")

        avg_score = (
            view.groupby("performance")["score"].mean()
        )

        st.bar_chart(avg_score)

    st.subheader("Average Score by Subject")

    subject_scores = (
        view.groupby("subject")["score"].mean()
    )

    st.bar_chart(subject_scores)


# -------------------- Relationships --------------------

with tab2:

    st.subheader("Attendance vs Score")

    st.scatter_chart(
        view,
        x="attendance",
        y="score",
        color="performance"
    )

    if len(view) > 1:

        correlation = view[
            ["attendance", "score"]
        ].corr().iloc[0, 1]

        st.write(
            f"Correlation: {correlation:.2f}"
        )

    else:
        st.write("Not enough data to calculate correlation.")


# -------------------- Data --------------------

with tab3:

    st.subheader("Filtered Student Data")

    st.dataframe(
        view,
        use_container_width=True
    )

    csv = view.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download Filtered Data",
        data=csv,
        file_name="students_filtered.csv",
        mime="text/csv"
    )


# -------------------- Footer --------------------

st.divider()

st.caption(
    "Student Performance Dashboard | DEPI Graduation Project"
)