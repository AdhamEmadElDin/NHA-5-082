import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
for sub in ("Data_cleaning", "DEPI_Data_Analysis_Deliverables", "airflow", "Sql"):
    sys.path.insert(0, str(PROJECT / sub))
