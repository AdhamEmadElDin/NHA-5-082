"""Milestone 1 - Data collection and preprocessing (script version of milestone1_data_cleaning.ipynb).

Run from anywhere:  python Data_cleaning/clean_data.py
Input : Data_cleaning/students_performance.csv        (raw, messy)
Output: Data_cleaning/students_performance_clean.csv  (clean, ready for SQL import)

Cleaning steps: standard nulls -> student_id -> name -> subject -> score -> attendance
(+ attendance_imputed flag) -> date -> duplicates -> performance band (High/Medium/Low).
The logic is identical to the notebook; the notebook explains each step, this script is
the automation-friendly version used by the Airflow DAG.
"""
import argparse
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_CSV = BASE_DIR / "students_performance.csv"
CLEAN_CSV = BASE_DIR / "students_performance_clean.csv"


def categorize(score):
    """High >= 80, Medium 60-79.99, Low < 60."""
    if score >= 80:
        return "High"
    elif score >= 60:
        return "Medium"
    return "Low"


def clean(df, verbose=True):
    """Return the cleaned DataFrame for a raw DataFrame read with dtype=str."""
    def log(*args):
        if verbose:
            print(*args)

    raw_rows = len(df)
    data = df.copy()

    # Standardize placeholder values as real nulls
    # (?i) = ignore case, so 'NA', 'Na', 'Absent' are caught too
    data = data.replace(r'(?i)^\s*(-|\?|na|n/a|nan|none|absent|ab|)\s*$', pd.NA, regex=True)

    data['student_id'] = data['student_id'].str.strip().str.upper()
    data['student_id'] = data['student_id'].str.replace(r'^(\d)', r'S\1', regex=True)
    data = data.dropna(subset=['student_id'])   # a row without an ID is useless

    data['name'] = data['name'].str.strip().str.replace(r'\s+', ' ', regex=True).str.title()

    # most common name per student_id
    name_map = data.dropna(subset=['name']).groupby('student_id')['name'].agg(lambda s: s.mode()[0])
    data['name'] = data['student_id'].map(name_map)   # one consistent name per ID
    data = data.dropna(subset=['name'])

    subject_map = {
        'mathematics': 'Mathematics', 'math': 'Mathematics', 'maths': 'Mathematics', 'mathmatics': 'Mathematics',
        'statistics': 'Statistics', 'stats': 'Statistics', 'statistcs': 'Statistics',
        'physics': 'Physics', 'phys': 'Physics', 'physcis': 'Physics',
        'chemistry': 'Chemistry', 'chemestry': 'Chemistry', 'chem': 'Chemistry',
        'biology': 'Biology', 'bio': 'Biology', 'biolgy': 'Biology',
        'english': 'English', 'eng': 'English',
        'arabic': 'Arabic',
        'history': 'History', 'histroy': 'History',
        'economics': 'Economics', 'econ': 'Economics', 'economcs': 'Economics',
        'computer science': 'Computer Science', 'comp sci': 'Computer Science',
        'cs': 'Computer Science', 'computer sceince': 'Computer Science',
        'database systems': 'Database Systems', 'database system': 'Database Systems',
        'db systems': 'Database Systems', 'databases': 'Database Systems',
        'data warehousing': 'Data Warehousing', 'data warehouse': 'Data Warehousing', 'dwh': 'Data Warehousing',
    }
    data['subject'] = data['subject'].str.strip().str.lower().map(subject_map)
    data = data.dropna(subset=['subject'])
    log(sorted(data['subject'].unique()))

    data['score'] = (data['score'].str.replace('%', '', regex=False)
                                  .str.replace(',', '.', regex=False)
                                  .str.strip())
    data['score'] = pd.to_numeric(data['score'], errors='coerce')
    data.loc[~data['score'].between(0, 100), 'score'] = pd.NA

    log('Missing scores:', data['score'].isna().sum())
    data = data.dropna(subset=['score'])   # score is the main measure, so we don't invent it

    data['attendance'] = (data['attendance'].str.replace('%', '', regex=False)
                                            .str.replace(',', '.', regex=False)
                                            .str.strip())
    data['attendance'] = pd.to_numeric(data['attendance'], errors='coerce')

    # fractions (0-1) -> percentage
    data.loc[data['attendance'] <= 1, 'attendance'] *= 100
    # impossible values -> null
    data.loc[~data['attendance'].between(0, 100), 'attendance'] = pd.NA

    # remember which rows are about to be filled, BEFORE filling
    data['attendance_imputed'] = data['attendance'].isna().astype(int)

    # fix nulls with the median
    data['attendance'] = data['attendance'].fillna(data['attendance'].median()).round(1)
    log('Attendance values filled with median:', data['attendance_imputed'].sum())

    formats = ['%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y', '%d.%m.%Y', '%Y/%m/%d', '%d %b %Y', '%B %d, %Y']

    def parse_date(s):
        out = pd.Series(pd.NaT, index=s.index, dtype='datetime64[ns]')
        for f in formats:
            out = out.fillna(pd.to_datetime(s, format=f, errors='coerce'))
        return out

    data['date'] = parse_date(data['date'].str.strip())
    log('Unparsed dates:', data['date'].isna().sum())
    data = data.dropna(subset=['date'])
    data['date'] = data['date'].dt.date   # keep YYYY-MM-DD only

    before = len(data)
    data = data.drop_duplicates()
    # same student + subject + date should appear only once
    # (keep='first' = the first row in the file wins; the file has no timestamp to decide a 'latest')
    data = data.drop_duplicates(subset=['student_id', 'subject', 'date'], keep='first')
    log('Duplicates removed:', before - len(data))

    def categorize(score):
        if score >= 80:
            return 'High'
        elif score >= 60:
            return 'Medium'
        return 'Low'

    data['performance'] = data['score'].apply(categorize)

    data = data.sort_values(['student_id', 'date']).reset_index(drop=True)
    data = data[['student_id', 'name', 'subject', 'score', 'date', 'attendance', 'attendance_imputed', 'performance']]

    log(f'Rows: {raw_rows} -> {len(data)}')
    log('Students:', data['student_id'].nunique())
    log('Nulls left:', data.isna().sum().sum())
    log()

    return data


def main(raw_path=RAW_CSV, out_path=CLEAN_CSV):
    # Read everything as text first, so messy values (like '53.3%' or '61,7') don't break loading
    df = pd.read_csv(raw_path, dtype=str)
    print("Raw shape:", df.shape)
    data = clean(df)
    data.to_csv(out_path, index=False)
    print("Saved:", out_path)
    return data


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--raw", default=RAW_CSV, type=Path)
    ap.add_argument("--out", default=CLEAN_CSV, type=Path)
    a = ap.parse_args()
    main(a.raw, a.out)
