# 2. Lecturer Review

This page is filled in by the lecturer. The team has completed the "Suggested improvements" section from its own review so the lecturer can confirm or extend it.

## 2.1 Feedback & Evaluation (lecturer)

| Item | Lecturer comment | Date |
|---|---|---|
| Proposal approval | [to be completed by the lecturer] | |
| Team formation and roles approved | [to be completed by the lecturer] | |
| Requirements and design review | [to be completed by the lecturer] | |
| Final evaluation | [to be completed by the lecturer] | |

## 2.2 Suggested Improvements (team's own review)

| Area | Improvement | Why |
|---|---|---|
| Data | Obtain a dataset with continuous monthly coverage | The raw file has no records for 2025-11 and 2026-01 and only 157 for 2026-03, so trends cover five months |
| Data | Collect more attendance values at the source | 512 attendance values (5.6%) had to be median-filled |
| Analysis | Add more factors (class, teacher, assignments) | Attendance explains little of the score (Pearson r about 0.18) |
| Dashboard | Add login and role-based views (teacher / administrator) | Currently everyone sees every student |
| Dashboard | Add student-level drill-down and an early-warning list (`students_at_risk` query already exists) | Helps teachers act, not only observe |
| Operations | Run Airflow on a server and connect the dashboard to a production database (PostgreSQL) | SQLite is perfect for a demo but not for many concurrent users |

## 2.3 Final Grading Criteria

The marks breakdown is defined by the lecturer and the initiative. Fill in the table when it is announced; the evidence column shows where each part is in the repository.

| Criterion | Marks | Evidence in this repository |
|---|---|---|
| Documentation | [ ] | `docs/`, proposal, final report |
| Implementation | [ ] | `Data_cleaning/`, `Sql/`, `DEPI_Data_Analysis_Deliverables/`, `Visualizations/`, `Streamlit/`, `airflow/` |
| Testing | [ ] | `tests/`, `docs/06_Testing_and_QA.md`, `docs/testing/test_results.txt` |
| Presentation | [ ] | Presentation slides, infographic, live demo |
