# DEPI Student Performance — Data Analysis Deliverables

## Contents
- `analysis.py`: reusable pandas analysis script.
- `analysis.ipynb`: notebook walkthrough.
- `data/students_performance_clean.csv`: cleaned input dataset copied from the supplied project.
- `insights/`: generated KPI, subject, performance, attendance, correlation, monthly, and student summaries plus charts and executive summary.
- `sql/analysis_queries.sql`: MySQL queries for complementary analysis.

## Run
Install dependencies: `pip install pandas matplotlib jupyter`
From this folder run: `python analysis.py`
Then open `analysis.ipynb` in Jupyter. The notebook expects the working directory to be this folder.

## Data definitions
Each CSV row is a student-subject-date record. Use `COUNT(*)` for records and `COUNT(DISTINCT student_id)` for unique students. The performance categories were created in the supplied cleaning notebook: High >= 80, Medium >= 60 and < 80, Low < 60.

## Important caveats
The supplied cleaning notebook fills missing attendance with the median. Monthly coverage is uneven, and months without records are not evidence of zero activity. The results are descriptive and do not establish causality.
