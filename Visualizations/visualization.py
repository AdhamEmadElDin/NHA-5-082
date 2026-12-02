"""Charts for the Student Performance Dashboard - Person 4 (Matplotlib + Seaborn).

Run `python visualization.py` to save every chart as a PNG in charts/.
Person 5 can also import the functions and show them with st.pyplot(fig).
"""
import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ---- Settings: adjust to match Person 1 / Person 2's real names ----
DB_PATH = "database.db"
TABLE = "students"
CSV_FALLBACK = "Data_cleaning\students_performance_clean.csv"
OUT_DIR = Path("charts")

COL_SCORE = "score"
COL_ATTENDANCE = "attendance"
COL_CATEGORY = "performance"
COL_DATE = "date"  # optional, only used for the trend line

sns.set_theme(style="whitegrid")


def load_data() -> pd.DataFrame:
    if Path(DB_PATH).exists():
        with sqlite3.connect(DB_PATH) as conn:
            return pd.read_sql(f"SELECT * FROM {TABLE}", conn)
    return pd.read_csv(CSV_FALLBACK)


def score_distribution(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.histplot(df[COL_SCORE], bins=20, kde=True, ax=ax)
    ax.set(title="Score distribution", xlabel="Score", ylabel="Students")
    return fig


def performance_counts(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    order = df[COL_CATEGORY].value_counts().index
    sns.countplot(data=df, x=COL_CATEGORY, order=order, ax=ax)
    ax.set(title="Students per performance level", xlabel="", ylabel="Students")
    return fig


def avg_score_by_category(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.barplot(data=df, x=COL_CATEGORY, y=COL_SCORE, errorbar=None, ax=ax)
    ax.set(title="Average score per level", xlabel="", ylabel="Average score")
    return fig


def attendance_vs_score(df):
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.scatterplot(data=df, x=COL_ATTENDANCE, y=COL_SCORE, hue=COL_CATEGORY, ax=ax)
    ax.set(title="Attendance vs. score", xlabel="Attendance", ylabel="Score")
    return fig


def correlation_heatmap(df):
    fig, ax = plt.subplots(figsize=(6, 5))
    sns.heatmap(df.select_dtypes("number").corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
    ax.set_title("Correlation between numeric columns")
    return fig


def score_trend(df):
    """Monthly average score. Returns None if there is no date column."""
    if COL_DATE not in df.columns:
        return None
    data = df.assign(**{COL_DATE: pd.to_datetime(df[COL_DATE], errors="coerce")}).dropna(subset=[COL_DATE])
    monthly = data.set_index(COL_DATE)[COL_SCORE].resample("MS").mean().reset_index()
    fig, ax = plt.subplots(figsize=(7, 4))
    sns.lineplot(data=monthly, x=COL_DATE, y=COL_SCORE, marker="o", ax=ax)
    ax.set(title="Average score over time", xlabel="", ylabel="Average score")
    return fig


CHARTS = {
    "score_distribution": score_distribution,
    "performance_counts": performance_counts,
    "avg_score_by_category": avg_score_by_category,
    "attendance_vs_score": attendance_vs_score,
    "correlation_heatmap": correlation_heatmap,
    "score_trend": score_trend,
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
