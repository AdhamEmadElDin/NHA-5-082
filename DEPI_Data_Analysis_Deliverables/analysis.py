"""Student Performance Dashboard - Data Analysis
Run from any directory: python analysis.py
Input: ../Data_cleaning/students_performance_clean.csv (the single cleaned CSV of the project)
Outputs: insights/*.csv, insights/*.md, insights/charts/*.png
"""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT = BASE_DIR.parent / "Data_cleaning" / "students_performance_clean.csv"
DEFAULT_OUTPUT = BASE_DIR / "insights"


def load_data(path=DEFAULT_INPUT):
    df = pd.read_csv(path)
    required = {"student_id", "name", "subject", "score", "date", "attendance", "performance"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    if "attendance_imputed" not in df.columns:
        df["attendance_imputed"] = 0   # older CSVs: treat every attendance value as original
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    for col in ["score", "attendance"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=list(required)).copy()
    if not df["score"].between(0, 100).all() or not df["attendance"].between(0, 100).all():
        raise ValueError("Score and attendance must be between 0 and 100.")
    return df


def describe_corr(r):
    """Plain-English label for a Pearson correlation (handles negative values correctly)."""
    size = abs(r)
    strength = "very weak" if size < .1 else "weak" if size < .3 else "moderate" if size < .7 else "strong"
    return f"{strength} {'positive' if r >= 0 else 'negative'}"


def analyze(df, output_dir=DEFAULT_OUTPUT):
    output_dir = Path(output_dir)
    charts_dir = output_dir / "charts"
    charts_dir.mkdir(parents=True, exist_ok=True)

    # Record-level KPIs: each row is one student-subject-date performance record.
    kpis = pd.DataFrame([
        ("Total records", len(df), "records"),
        ("Unique students", df.student_id.nunique(), "students"),
        ("Unique subjects", df.subject.nunique(), "subjects"),
        ("Average score", round(df.score.mean(), 2), "out of 100"),
        ("Average attendance", round(df.attendance.mean(), 2), "%"),
        ("Highest score", round(df.score.max(), 2), "out of 100"),
        ("Lowest score", round(df.score.min(), 2), "out of 100"),
        ("Median score", round(df.score.median(), 2), "out of 100"),
        ("Average student-level score", round(df.groupby("student_id").score.mean().mean(), 2), "unweighted mean of student averages"),
        ("Start date", df.date.min().date().isoformat(), "date"),
        ("End date", df.date.max().date().isoformat(), "date"),
    ], columns=["kpi", "value", "unit_or_definition"])
    kpis.to_csv(output_dir / "kpi_summary.csv", index=False)

    performance = (df.performance.value_counts().rename_axis("performance").reset_index(name="records"))
    performance["percentage"] = (performance.records / len(df) * 100).round(2)
    performance.to_csv(output_dir / "performance_distribution.csv", index=False)

    subject = (df.groupby("subject").agg(records=("score", "size"), average_score=("score", "mean"), median_score=("score", "median"), average_attendance=("attendance", "mean"), high_records=("performance", lambda s: (s == "High").sum()), low_records=("performance", lambda s: (s == "Low").sum())).reset_index())
    for c in ["average_score", "median_score", "average_attendance"]:
        subject[c] = subject[c].round(2)
    subject["high_percentage"] = (subject.high_records / subject.records * 100).round(2)
    subject["low_percentage"] = (subject.low_records / subject.records * 100).round(2)
    subject.sort_values("average_score", ascending=False).to_csv(output_dir / "subject_analysis.csv", index=False)

    # attendance averages use ORIGINAL attendance values only (median-filled ones are excluded)
    by_perf = (df.groupby("performance").agg(records=("score", "size"), average_score=("score", "mean")).reset_index()
                 .merge(df[df["attendance_imputed"] == 0].groupby("performance").attendance.mean().rename("average_attendance").reset_index(), on="performance"))
    by_perf[["average_score", "average_attendance"]] = by_perf[["average_score", "average_attendance"]].round(2)
    by_perf.to_csv(output_dir / "attendance_by_performance.csv", index=False)

    corr = df[["score", "attendance"]].corr(method="pearson").iloc[0, 1]
    observed = df[df["attendance_imputed"] == 0]
    corr_obs = observed[["score", "attendance"]].corr(method="pearson").iloc[0, 1]
    corr_out = pd.DataFrame([
        {"variable_1": "score", "variable_2": "attendance", "basis": "all records", "records": len(df),
         "pearson_correlation": round(corr, 4), "interpretation": describe_corr(corr)},
        {"variable_1": "score", "variable_2": "attendance", "basis": "original attendance only", "records": len(observed),
         "pearson_correlation": round(corr_obs, 4), "interpretation": describe_corr(corr_obs)},
    ])
    corr_out.to_csv(output_dir / "correlation_analysis.csv", index=False)

    monthly = (df.assign(month=df.date.dt.to_period("M").astype(str)).groupby("month").agg(records=("score", "size"), average_score=("score", "mean"), average_attendance=("attendance", "mean")).reset_index())
    monthly[["average_score", "average_attendance"]] = monthly[["average_score", "average_attendance"]].round(2)
    monthly.to_csv(output_dir / "monthly_trends.csv", index=False)

    students = (df.groupby(["student_id", "name"]).agg(records=("score", "size"), average_score=("score", "mean"), average_attendance=("attendance", "mean")).reset_index())
    students[["average_score", "average_attendance"]] = students[["average_score", "average_attendance"]].round(2)
    students.sort_values("average_score", ascending=False).to_csv(output_dir / "student_summary.csv", index=False)

    # Charts
    plt.figure(figsize=(8, 5))
    perf_order = [x for x in ["Low", "Medium", "High"] if x in performance.performance.values]
    p = performance.set_index("performance").reindex(perf_order)
    plt.bar(p.index, p.records)
    plt.title("Performance Distribution")
    plt.xlabel("Performance level")
    plt.ylabel("Number of records")
    plt.tight_layout(); plt.savefig(charts_dir / "performance_distribution.png", dpi=150); plt.close()

    splot = subject.sort_values("average_score")
    plt.figure(figsize=(9, 6)); plt.barh(splot.subject, splot.average_score)
    plt.title("Average Score by Subject"); plt.xlabel("Average score (out of 100)")
    plt.tight_layout(); plt.savefig(charts_dir / "average_score_by_subject.png", dpi=150); plt.close()

    plt.figure(figsize=(7, 5)); plt.scatter(df.attendance, df.score, alpha=.25, s=12)
    plt.title(f"Attendance vs Score (all records, Pearson r = {corr:.3f})")
    plt.xlabel("Attendance (%)"); plt.ylabel("Score")
    plt.tight_layout(); plt.savefig(charts_dir / "attendance_vs_score.png", dpi=150); plt.close()

    plt.figure(figsize=(9, 5)); plt.plot(monthly.month, monthly.average_score, marker="o")
    plt.title("Average Score by Observed Month"); plt.xlabel("Month"); plt.ylabel("Average score")
    plt.xticks(rotation=45); plt.tight_layout(); plt.savefig(charts_dir / "monthly_average_score.png", dpi=150); plt.close()

    # Facts for the narrative report
    top = subject.loc[subject.average_score.idxmax()]
    bottom = subject.loc[subject.average_score.idxmin()]
    low = performance.set_index("performance").loc["Low"]
    high = performance.set_index("performance").loc["High"]
    att_perf = by_perf.set_index("performance")
    att_gap = att_perf.loc["High", "average_attendance"] - att_perf.loc["Low", "average_attendance"]
    month_names = set(monthly.month)
    all_months = pd.period_range(df.date.min(), df.date.max(), freq="M").astype(str)
    missing_months = [m for m in all_months if m not in month_names]
    report = f"""# Student Performance — Analysis Insights\n\n## Dataset scope\n- **{len(df):,} records**, **{df.student_id.nunique():,} unique students**, and **{df.subject.nunique()} subjects**.\n- Observed dates: **{df.date.min().date()}** to **{df.date.max().date()}**.\n- Average score: **{df.score.mean():.2f}/100**. Average attendance: **{df.attendance.mean():.2f}%**.\n- The figures above are record-level averages unless explicitly described as student-level.\n\n## Key findings\n1. **Performance mix:** Medium accounts for **{(performance.set_index("performance").loc["Medium", "percentage"]):.2f}%** of records; High is **{high.percentage:.2f}%** and Low is **{low.percentage:.2f}%**. The dataset is therefore concentrated in the Medium band.\n2. **Subject differences:** {top.subject} has the highest average score (**{top.average_score:.2f}**), while {bottom.subject} has the lowest (**{bottom.average_score:.2f}**). The gap is **{top.average_score-bottom.average_score:.2f} points**. This is a difference in observed outcomes, not proof of subject difficulty.\n3. **Attendance and performance (original attendance values only):** High records have average attendance of **{att_perf.loc["High", "average_attendance"]:.2f}%**, compared with **{att_perf.loc["Low", "average_attendance"]:.2f}%** for Low records (a **{att_gap:.2f} percentage-point** gap).\n4. **Correlation:** Pearson correlation between attendance and score is **{corr:.3f}** on all records and **{corr_obs:.3f}** using only original (not median-filled) attendance values. This is a {describe_corr(corr_obs)} linear association; it does not establish causation.\n5. **Time coverage:** {len(monthly)} months contain records. Months in the date range with no records: **{', '.join(missing_months) if missing_months else 'None'}**. Treat month-to-month comparisons cautiously because coverage is uneven (some months may be partial).\n\n## Data-quality and interpretation cautions\n- The cleaning notebook fills missing attendance with the overall median ({int(df.attendance_imputed.sum()):,} records, {df.attendance_imputed.mean()*100:.1f}%) and marks them in `attendance_imputed`. Attendance averages by performance level use original values only; the all-records average and correlation include the filled values.\n- The dataset contains student-subject-date records, not one row per student. Use `student_id.nunique()` for unique student counts; row counts are records.\n- Performance bands follow the cleaning notebook: High ≥ 80, Medium 60–79.99, Low < 60.\n- The data show associations and descriptive patterns only. They do not identify causes or prove that attendance changes cause score changes.\n\n## Recommended follow-up questions\n- Investigate why Mathematics, Physics, and Statistics have comparatively high Low-record shares.\n- Confirm why November 2025 and January 2026 have no records and whether March 2026 is intentionally partial.\n- Compare student-level averages alongside record-level summaries to avoid students with more records receiving greater weight.\n"""
    (output_dir / "executive_summary.md").write_text(report, encoding="utf-8")
    return {"kpis": kpis, "performance": performance, "subject": subject, "by_perf": by_perf, "correlation": corr, "correlation_observed": corr_obs, "monthly": monthly, "students": students}


def main():
    parser = argparse.ArgumentParser(description="Analyze cleaned student performance data")
    parser.add_argument("--input", default=str(DEFAULT_INPUT), help="Path to cleaned CSV")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output insights directory")
    args = parser.parse_args()
    df = load_data(args.input)
    results = analyze(df, args.output)
    print(f"Analysis complete: {len(df):,} records, {df.student_id.nunique():,} students")
    print(f"Average score: {df.score.mean():.2f}; average attendance: {df.attendance.mean():.2f}%")
    print(f"Pearson correlation (attendance, score): {results['correlation']:.4f}")
    print(f"Outputs saved to: {Path(args.output).resolve()}")

if __name__ == "__main__":
    main()
