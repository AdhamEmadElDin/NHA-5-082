"""Run every query in Sql/queries_sqlite.sql against Sql/student_performance.db.

Run from anywhere:  python Sql/run_queries.py
Outputs (the "query result screenshots or exported data" deliverable):
  Sql/query_results/<query_name>.csv   one CSV per query
  docs/Query_Results.md                all results as readable tables (first 15 rows each)
Build the database first with:  python Sql/build_database.py
"""
import re
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "student_performance.db"
SQL_PATH = BASE_DIR / "queries_sqlite.sql"
OUT_DIR = BASE_DIR / "query_results"
REPORT = BASE_DIR.parent / "docs" / "Query_Results.md"


def parse_queries(text):
    """Split the .sql file into {name: (description, sql)} using the '-- name:' markers."""
    queries = {}
    for block in re.split(r"(?m)^-- name:\s*", text)[1:]:
        name, _, rest = block.partition("\n")
        desc = " ".join(l[2:].strip() for l in rest.splitlines() if l.startswith("--"))
        sql = "\n".join(l for l in rest.splitlines() if not l.startswith("--")).strip()
        queries[name.strip()] = (desc, sql)
    return queries


def main():
    if not DB_PATH.exists():
        raise SystemExit(f"{DB_PATH} not found - run: python Sql/build_database.py")
    queries = parse_queries(SQL_PATH.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(exist_ok=True)
    REPORT.parent.mkdir(exist_ok=True)
    md = ["# SQL Query Results", "",
          "Exported by `python Sql/run_queries.py` from `Sql/queries_sqlite.sql` "
          "(database: `Sql/student_performance.db`). Full results are in `Sql/query_results/*.csv`; "
          "this page shows the first 15 rows of each.", ""]
    with sqlite3.connect(DB_PATH) as conn:
        for name, (desc, sql) in queries.items():
            df = pd.read_sql(sql, conn)
            df.to_csv(OUT_DIR / f"{name}.csv", index=False)
            print(f"{name}: {len(df)} rows")
            md += [f"## {name}", "", desc, "", "```sql", sql, "```", "",
                   f"Rows returned: **{len(df)}**", "",
                   df.head(15).to_markdown(index=False), ""]
    REPORT.write_text("\n".join(md), encoding="utf-8")
    print("Wrote", REPORT)


if __name__ == "__main__":
    main()
