# Student Performance — Analysis Insights

## Dataset scope
- **9,147 records**, **1,000 unique students**, and **12 subjects**.
- Observed dates: **2025-10-12** to **2026-04-13**.
- Average score: **70.47/100**. Average attendance: **85.34%**.
- The figures above are record-level averages unless explicitly described as student-level.

## Key findings
1. **Performance mix:** Medium accounts for **54.40%** of records; High is **24.22%** and Low is **21.38%**. The dataset is therefore concentrated in the Medium band.
2. **Subject differences:** History has the highest average score (**74.87**), while Physics has the lowest (**65.78**). The gap is **9.09 points**. This is a difference in observed outcomes, not proof of subject difficulty.
3. **Attendance and performance (original attendance values only):** High records have average attendance of **87.76%**, compared with **82.52%** for Low records (a **5.24 percentage-point** gap).
4. **Correlation:** Pearson correlation between attendance and score is **0.180** on all records and **0.186** using only original (not median-filled) attendance values. This is a weak positive linear association; it does not establish causation.
5. **Time coverage:** 5 months contain records. Months in the date range with no records: **2025-11, 2026-01**. Treat month-to-month comparisons cautiously because coverage is uneven (some months may be partial).

## Data-quality and interpretation cautions
- The cleaning notebook fills missing attendance with the overall median (512 records, 5.6%) and marks them in `attendance_imputed`. Attendance averages by performance level use original values only; the all-records average and correlation include the filled values.
- The dataset contains student-subject-date records, not one row per student. Use `student_id.nunique()` for unique student counts; row counts are records.
- Performance bands follow the cleaning notebook: High ≥ 80, Medium 60–79.99, Low < 60.
- The data show associations and descriptive patterns only. They do not identify causes or prove that attendance changes cause score changes.

## Recommended follow-up questions
- Investigate why Mathematics, Physics, and Statistics have comparatively high Low-record shares.
- Confirm why November 2025 and January 2026 have no records and whether March 2026 is intentionally partial.
- Compare student-level averages alongside record-level summaries to avoid students with more records receiving greater weight.
