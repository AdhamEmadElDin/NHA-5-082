"""Charts for the Student Performance Dashboard (Matplotlib + Seaborn).

Run `python visualization.py` (from any folder) to save every chart as a PNG in Visualizations/charts/.
The Streamlit app can also import the functions and show them with st.pyplot(fig).

Data source: Sql/student_performance.db (view v_student_performance) if it exists,
otherwise Data_cleaning/students_performance_clean.csv.
Note: every row is one student-subject-date RECORD, so counts below are records, not unique students.
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = BASE_DIR.parent
DB_PATH = PROJECT_DIR / "Sql" / "student_performance.db"
DB_VIEW = "v_student_performance"
CSV_PATH = PROJECT_DIR / "Data_cleaning" / "students_performance_clean.csv"
OUT_DIR = BASE_DIR / "charts"

COL_SCORE = "score"
COL_ATTENDANCE = "attendance"
COL_CATEGORY = "performance"
COL_SUBJECT = "subject"
COL_DATE = "date"
LEVEL_ORDER = ["Low", "Medium", "High"]

sns.set_theme(style="whitegrid")


def load_data() -> pd.DataFrame:
    if DB_PATH.exists():
        with sqlite3.connect(DB_PATH) as conn:
            df = pd.read_sql(f"SELECT * FROM {DB_VIEW}", conn)
    else:
        df = pd.read_csv(CSV_PATH)
    df[COL_DATE] = pd.to_datetime(df[COL_DATE], errors="coerce")
    return df


def score_distribution(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(df[COL_SCORE], bins=20, kde=True, ax=ax)
    ax.set(title="Score distribution", xlabel="Score", ylabel="Records")
    return fig


def performance_counts(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.countplot(data=df, x=COL_CATEGORY, order=LEVEL_ORDER, ax=ax)
    ax.set(title="Records per performance level", xlabel="", ylabel="Records")
    return fig


def avg_attendance_by_category(df):
    """Attendance per level. (Score per level would be circular: the level is built from the score.)
    Uses only original attendance values, not the median-filled ones."""
    data = df[df["attendance_imputed"] == 0] if "attendance_imputed" in df else df
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(data=data, x=COL_CATEGORY, y=COL_ATTENDANCE, order=LEVEL_ORDER, errorbar=None, ax=ax)
    ax.set(title="Average attendance per performance level", xlabel="", ylabel="Average attendance (%)")
    return fig


def avg_score_by_subject(df):
    fig, ax = plt.subplots(figsize=(8, 5))
    order = df.groupby(COL_SUBJECT)[COL_SCORE].mean().sort_values().index
    sns.barplot(data=df, y=COL_SUBJECT, x=COL_SCORE, order=order, errorbar=None, ax=ax)
    ax.set(title="Average score per subject", xlabel="Average score", ylabel="")
    return fig


def attendance_vs_score(df):
    data = df[df["attendance_imputed"] == 0] if "attendance_imputed" in df else df
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.scatterplot(data=data, x=COL_ATTENDANCE, y=COL_SCORE, hue=COL_CATEGORY,
                    hue_order=LEVEL_ORDER, alpha=0.5, s=14, ax=ax)
    ax.set(title="Attendance vs. score (original attendance values only)",
           xlabel="Attendance (%)", ylabel="Score")
    return fig


def correlation_heatmap(df):
    cols = [c for c in (COL_SCORE, COL_ATTENDANCE) if c in df.columns]
    data = df[df["attendance_imputed"] == 0] if "attendance_imputed" in df else df
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(data[cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation: score vs attendance")
    return fig


def score_trend(df):
    """Monthly average score. Only months that have records are drawn (no fake line across empty months)."""
    data = df.dropna(subset=[COL_DATE])
    monthly = (data.assign(month=data[COL_DATE].dt.to_period("M").astype(str))
                   .groupby("month")[COL_SCORE].mean().reset_index())
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.pointplot(data=monthly, x="month", y=COL_SCORE, ax=ax, linestyle="none")
    # fixed y-range so a 0.6-point difference does not look like a big drop
    ax.set(title="Average score per month (months with data only)", xlabel="", ylabel="Average score", ylim=(0, 100))
    return fig


def attendance_heatmap(df):
    """Attendance heatmap: average attendance (%) for every subject x month (original values only)."""
    data = df[df["attendance_imputed"] == 0] if "attendance_imputed" in df else df
    data = data.dropna(subset=[COL_DATE])
    grid = (data.assign(month=data[COL_DATE].dt.to_period("M").astype(str))
                .pivot_table(index=COL_SUBJECT, columns="month", values=COL_ATTENDANCE, aggfunc="mean"))
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.heatmap(grid, annot=True, fmt=".1f", cmap="YlGnBu", vmin=75, vmax=95,
                cbar_kws={"label": "Average attendance (%)"}, ax=ax)
    ax.set(title="Attendance heatmap: subject x month (months with data only)", xlabel="", ylabel="")
    return fig


CHARTS = {
    "score_distribution": score_distribution,
    "performance_counts": performance_counts,
    "avg_attendance_by_category": avg_attendance_by_category,
    "avg_score_by_subject": avg_score_by_subject,
    "attendance_vs_score": attendance_vs_score,
    "correlation_heatmap": correlation_heatmap,
    "score_trend": score_trend,
    "attendance_heatmap": attendance_heatmap,
}


def save_all(df):
    OUT_DIR.mkdir(exist_ok=True)
    for name, make_chart in CHARTS.items():
        fig = make_chart(df)
        if fig is None:
            continue
        fig.tight_layout()
        fig.savefig(OUT_DIR / f"{name}.png", dpi=150)
        plt.close(fig)
        print(f"saved charts/{name}.png")


if __name__ == "__main__":
    save_all(load_data())
