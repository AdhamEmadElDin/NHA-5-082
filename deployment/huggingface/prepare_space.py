"""Build a ready-to-upload Hugging Face Space folder.

Run from anywhere:  python deployment/huggingface/prepare_space.py
Creates deployment/hf_space_build/ containing only what the dashboard needs:
  README.md (Space settings), requirements.txt, Streamlit/app.py,
  Sql/student_performance.db, Data_cleaning/students_performance_clean.csv
Then upload that folder's contents to a new Streamlit Space (see deployment/DEPLOYMENT.md).
"""
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
OUT = PROJECT / "deployment" / "hf_space_build"

FILES = {
    PROJECT / "Streamlit" / "app.py": "Streamlit/app.py",
    PROJECT / "Sql" / "student_performance.db": "Sql/student_performance.db",
    PROJECT / "Data_cleaning" / "students_performance_clean.csv": "Data_cleaning/students_performance_clean.csv",
    PROJECT / "deployment" / "requirements-deploy.txt": "requirements.txt",
    HERE / "README_space.md": "README.md",
}

if OUT.exists():
    shutil.rmtree(OUT)
for src, rel in FILES.items():
    dest = OUT / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
print(f"Space folder ready: {OUT}")
for p in sorted(OUT.rglob("*")):
    if p.is_file():
        print("  ", p.relative_to(OUT))
