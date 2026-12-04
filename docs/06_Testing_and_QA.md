# 6. Testing & Quality Assurance

## 6.1 Test Plan

| Item | Description |
|---|---|
| Objective | Prove that the data is clean, the database matches the CSV, the analysis numbers are consistent, the pipeline is repeatable and the dashboard works with and without filters |
| Levels | Unit tests (cleaning functions), integration tests (CSV -> database -> analysis -> validation, full pipeline in a clean copy), system tests (Streamlit app with Streamlit's `AppTest`), user acceptance testing (manual checklist below) |
| Tools | `pytest` 9, `streamlit.testing.v1.AppTest`, GitHub Actions |
| How to run | `pip install -r requirements-dev.txt` then `pytest -v` from the project root |
| Environment | Python 3.12, Linux; the same commands work on Windows and macOS |
| Entry criteria | All pipeline scripts run without errors |
| Exit criteria | All automated tests pass; no open high-severity bug; UAT checklist signed off by two team members |

## 6.2 Test Cases (automated)

Result of the last run: **31 passed, 0 failed** (`docs/testing/test_results.txt`).

| ID | Test (function in `tests/`) | Expected result | Result |
|---|---|---|---|
| TC01 | `test_clean_csv_has_expected_columns` | 8 columns in the agreed order | Pass |
| TC02 | `test_clean_csv_has_no_nulls` | 0 missing values | Pass |
| TC03 | `test_scores_and_attendance_in_range` | score and attendance between 0 and 100 | Pass |
| TC04 | `test_no_duplicate_student_subject_date` | no duplicate (student, subject, date) | Pass |
| TC05 | `test_student_ids_have_s_prefix` | every id matches `S` + digits | Pass |
| TC06 | `test_twelve_standard_subjects` | exactly 12 subject names | Pass |
| TC07 | `test_performance_bands_match_scores` | every level agrees with the score rule | Pass |
| TC08 | `test_band_boundaries` | 80 High, 79.99 Medium, 60 Medium, 59.9 Low | Pass |
| TC09 | `test_clean_handles_messy_rows` | `%`, decimal comma, fraction attendance, three date formats, missing `S`, typos, duplicates, bad score handled | Pass |
| TC10 | `test_cleaning_script_reproduces_committed_csv` | script output equals the delivered clean CSV | Pass |
| TC11 | `test_database_table_counts` | 1,000 students, 12 subjects, 9,147 records | Pass |
| TC12 | `test_view_matches_csv` | view has 9,147 rows and the same score sum as the CSV | Pass |
| TC13 | `test_no_orphan_foreign_keys` | no record without a student or subject | Pass |
| TC14 | `test_unique_constraint_blocks_duplicate_record` | inserting a duplicate raises `IntegrityError` | Pass |
| TC15 | `test_top_performers_by_subject_returns_top3_per_subject` | 12 subjects, at most 3 ranks each, scores descending | Pass |
| TC16 | `test_attendance_trend_has_only_months_with_data` | months 2025-10, 2025-12, 2026-02, 2026-03, 2026-04 | Pass |
| TC17 | `test_average_score_by_month_matches_pandas` | SQL result equals pandas result | Pass |
| TC18 | `test_kpi_summary_matches_clean_data` | KPIs match the clean CSV | Pass |
| TC19-22 | `test_correlation_labels` (4 cases) | plain-English labels for r values, including negative | Pass |
| TC23 | `test_all_expected_charts_exist` | key chart files exist | Pass |
| TC24 | `test_validate_outputs_passes` | CSV, database and analysis agree on 9,147 records | Pass |
| TC25 | `test_dag_file_defines_expected_tasks` | DAG defines the six tasks | Pass |
| TC26 | `test_full_pipeline_reproduces_results_in_a_clean_copy` | rebuilding everything gives an identical clean CSV | Pass |
| TC27 | `test_dashboard_loads_without_errors` | no exception, title shown | Pass |
| TC28 | `test_dashboard_kpis_match_dataset` | 1000 students, 9147 records, average score 70.47 | Pass |
| TC29 | `test_subject_filter_reduces_records` | one subject gives fewer records, not zero | Pass |
| TC30 | `test_empty_filter_does_not_crash` | no subjects selected: no error, average shows "-" | Pass |
| TC31 | `test_hugging_face_build_runs` | the built Space folder runs and shows 9147 records | Pass |

## 6.3 Automated Testing

* Test scripts: `tests/test_pipeline.py`, `tests/test_dashboard.py`, shared setup in `tests/conftest.py`.
* CI: `.github/workflows/ci.yml` runs the pipeline and all tests on every push and pull request (it runs after the repository is on GitHub).

## 6.4 Manual User Acceptance Test (to be completed by two team members)

| # | Step | Expected result | Tester | Pass / Fail |
|---|---|---|---|---|
| UAT1 | Run `streamlit run Streamlit/app.py` | Browser opens, title and four KPI cards are shown | | |
| UAT2 | Untick all subjects except one | KPIs and charts change to that subject | | |
| UAT3 | Move the score slider to 80-100 | Only High records remain | | |
| UAT4 | Untick "Attendance charts: original values only" | Attendance numbers change slightly | | |
| UAT5 | Open the Relationships tab | Scatter chart and correlation (about 0.19) are shown | | |
| UAT6 | Open the Data tab and click Download | A CSV with the filtered rows downloads | | |
| UAT7 | Open the deployed Hugging Face link | Same dashboard as local | | |
| UAT8 | Run `python airflow/pipeline_tasks.py` | Ends with "Validation passed: 9,147 records" | | |

## 6.5 Bug Reports

Issues found while reviewing and finishing the project, and their resolution. Add new rows if you find more.

| ID | Found in | Description | Severity | Resolution | Status |
|---|---|---|---|---|---|
| BUG-01 | SQL | No query for "top performers by subject" (only top students overall) | Medium | Added `top_performers_by_subject` to `Sql/queries_sqlite.sql` and `analysis_queries.sql`; covered by TC15 | Fixed |
| BUG-02 | Visualization | No attendance heatmap; only a score/attendance correlation heatmap | Medium | Added `attendance_heatmap` (subject x month) to `visualization.py` | Fixed |
| BUG-03 | Visualization | No notebook with visualizations, only a script | Medium | Added executed `Visualizations/visualization.ipynb` | Fixed |
| BUG-04 | Cleaning | Cleaning existed only as a notebook, so it could not be scheduled | Medium | Added `Data_cleaning/clean_data.py`; TC10 proves identical output | Fixed |
| BUG-05 | Visualization notebook | First version of the notebook showed no charts because `visualization.py` selects the non-interactive `Agg` backend | Low | Notebook switches to the inline backend after importing the module | Fixed |
| BUG-06 | Documentation | ER diagrams (`erdplus.png`, `erdplus_2.png`) do not show `attendance_imputed`; the conceptual diagram names the second entity "Has_Records" instead of Subjects | Low | Generated `docs/diagrams/erd_current.png` from the real schema; ERDPlus files unchanged | Fixed in docs, re-export ERDPlus recommended |
| BUG-07 | Cleaning notebook output | Notebook prints "539 attendance values filled" but the delivered data has 512 (5.6%) | Low | Not a data error: 27 of those rows are removed later (unparsed dates, duplicates). Explained in the final report | Documented |
| BUG-08 | Query results | Several subjects have top scores of 100 with only 1-3 records, so "top performers" are not very distinctive | Low | Ties are broken by number of records and id; limitation documented | Known limitation |
| BUG-09 | Airflow | The DAG could not be run inside a real Airflow installation in the build environment | Medium | The same steps are executed and validated by `pipeline_tasks.py` (TC24, TC26) and the DAG file is syntax- and structure-tested (TC25). Run `airflow dags test student_performance_pipeline 2026-12-01` on your Airflow machine and note the result here | Open |
| BUG-10 | Deployment | Hugging Face deployment and Docker image were not built online in the build environment | Medium | `prepare_space.py` output is tested (TC31). Deploy and add the public link to the README | Open |
