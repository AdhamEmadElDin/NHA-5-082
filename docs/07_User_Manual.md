# 7. User Manual

## 7.1 For teachers and administrators (using the dashboard)

**Open the dashboard:** use the link given by the team (Hugging Face Space), or run it locally (section 7.2).

1. **Header and caption** - the title and a line telling you where the data comes from (SQLite database or cleaned CSV).
2. **Filters (left sidebar)**
   * *Select Subjects* - choose one or more subjects (all selected by default).
   * *Performance Level* - Low (score under 60), Medium (60 to under 80), High (80 and above).
   * *Score Range* - drag the slider to keep only scores in a range.
   * *Attendance charts: original values only* - ticked by default. About 5% of attendance values were missing and were filled with the median; tick keeps them out of the attendance charts and the correlation.
3. **Key Performance Indicators** (screenshots: `docs/screenshots/`). Average Attendance shows 85.30 while the report KPI is 85.34 because the dashboard uses original attendance values only by default; - Total Students (unique), Total Records (one record = one student, one subject, one date), Average Score, Average Attendance (%). They change with the filters.
4. **Tabs**
   * *Overview* - records per performance level, average attendance by performance level, average score by subject.
   * *Relationships* - scatter chart of attendance against score and the Pearson correlation. A weak positive value (about 0.19) means higher attendance goes with slightly higher scores; it does not prove cause.
   * *Data* - the filtered table and a **Download Filtered Data** button (CSV).
5. **If nothing is shown:** you probably removed all subjects or levels. Tick at least one of each. KPIs show "-" when no record matches.

## 7.2 For the data team (running the project)

**Requirements:** Python 3.10 or newer, about 200 MB of disk space, any modern browser.

```bash
# 1. get the code
git clone <repository-url>
cd Student_Performance_Dashboard

# 2. install (a virtual environment is recommended)
python -m venv .venv
.venv\Scripts\activate        # Windows        (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

# 3. run the pipeline (all steps except the dashboard)
python airflow/pipeline_tasks.py

# 4. start the dashboard
streamlit run Streamlit/app.py       # opens http://localhost:8501
```

Run steps individually:

| Step | Command | Result |
|---|---|---|
| Clean data | `python Data_cleaning/clean_data.py` (or run the notebook) | `students_performance_clean.csv` |
| Build database | `python Sql/build_database.py` | `Sql/student_performance.db` |
| SQL queries | `python Sql/run_queries.py` | `Sql/query_results/*.csv`, `docs/Query_Results.md` |
| Analysis | `python DEPI_Data_Analysis_Deliverables/analysis.py` | `insights/` |
| Charts | `python Visualizations/visualization.py` | `Visualizations/charts/*.png` |
| Tests | `pip install -r requirements-dev.txt` then `pytest -v` | 31 tests |

**Use your own data:** replace `Data_cleaning/students_performance.csv` with a file that has the columns `student_id, name, subject, score, date, attendance`, add any new subject spellings to `subject_map` in `clean_data.py`, then run the pipeline again.

**MySQL users:** run `Sql/Full_Table.sql` (edit the `LOAD DATA LOCAL INFILE` path first), then `Sql/divided_Table_for_erd_Schema.sql`, then `Sql/analysis_queries.sql` in MySQL Workbench.

## 7.3 Troubleshooting

| Problem | Fix |
|---|---|
| `Could not find ... student_performance.db or ... clean.csv` | Run the cleaning step and `build_database.py` |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt` |
| Port 8501 is busy | `streamlit run Streamlit/app.py --server.port 8502` |
| `LOAD DATA LOCAL INFILE` is blocked in MySQL | `SET GLOBAL local_infile = 1;` or use the Workbench import wizard |
| Charts missing in the notebook | Run the first cell first; the notebook must be opened from the `Visualizations` folder |
