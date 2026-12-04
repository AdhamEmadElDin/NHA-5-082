"""Build a small SQLite database from the cleaned CSV, using the same 3-table design as the MySQL ERD.

Run from anywhere:  python Sql/build_database.py
Output: Sql/student_performance.db
  tables: students, subjects, performance_records
  view:   v_student_performance  (the 3 tables joined back into one flat table)

visualization.py and the Streamlit app read this view when the .db file exists,
and fall back to the CSV when it does not.
"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR.parent / "Data_cleaning" / "students_performance_clean.csv"
DB_PATH = BASE_DIR / "student_performance.db"

SCHEMA = """
DROP VIEW  IF EXISTS v_student_performance;
DROP TABLE IF EXISTS performance_records;
DROP TABLE IF EXISTS subjects;
DROP TABLE IF EXISTS students;

CREATE TABLE students (
    student_id TEXT PRIMARY KEY,
    name       TEXT NOT NULL
);
CREATE TABLE subjects (
    subject_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    subject_name TEXT NOT NULL UNIQUE
);
CREATE TABLE performance_records (
    record_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id         TEXT    NOT NULL REFERENCES students(student_id),
    subject_id         INTEGER NOT NULL REFERENCES subjects(subject_id),
    score              REAL,
    date               TEXT,
    attendance         REAL,
    attendance_imputed INTEGER NOT NULL DEFAULT 0,
    performance        TEXT,
    UNIQUE (student_id, subject_id, date)
);
CREATE VIEW v_student_performance AS
SELECT pr.record_id, pr.student_id, st.name, su.subject_name AS subject,
       pr.score, pr.date, pr.attendance, pr.attendance_imputed, pr.performance
FROM performance_records pr
JOIN students st ON st.student_id = pr.student_id
JOIN subjects su ON su.subject_id = pr.subject_id;
"""


def main():
    df = pd.read_csv(CSV_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        conn.executemany("INSERT INTO students VALUES (?, ?)",
                         df[["student_id", "name"]].drop_duplicates().itertuples(index=False))
        conn.executemany("INSERT INTO subjects (subject_name) VALUES (?)",
                         [(s,) for s in sorted(df["subject"].unique())])
        subject_ids = dict(conn.execute("SELECT subject_name, subject_id FROM subjects"))
        rows = [
            (r.student_id, subject_ids[r.subject], r.score, r.date, r.attendance,
             int(r.attendance_imputed), r.performance)
            for r in df.itertuples(index=False)
        ]
        conn.executemany(
            "INSERT INTO performance_records (student_id, subject_id, score, date, attendance, "
            "attendance_imputed, performance) VALUES (?, ?, ?, ?, ?, ?, ?)", rows)
        n = conn.execute("SELECT COUNT(*) FROM v_student_performance").fetchone()[0]
    print(f"Built {DB_PATH.name}: {n:,} records from {CSV_PATH.name}")


if __name__ == "__main__":
    main()
