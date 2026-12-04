"""Streamlit dashboard tests using Streamlit's built-in AppTest (no browser needed)."""
import subprocess
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT = Path(__file__).resolve().parent.parent
APP = PROJECT / "Streamlit" / "app.py"


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def test_dashboard_loads_without_errors():
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    assert not at.exception
    assert at.title[0].value.endswith("Student Performance Dashboard")


def test_dashboard_kpis_match_dataset():
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    m = _metrics(at)
    assert m["Total Students"] == "1000"
    assert m["Total Records"] == "9147"
    assert m["Average Score"] == "70.47"


def test_subject_filter_reduces_records():
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    all_records = int(_metrics(at)["Total Records"])
    subject_box = at.sidebar.multiselect[0]
    subject_box.set_value([subject_box.options[0]]).run()
    assert not at.exception
    assert 0 < int(_metrics(at)["Total Records"]) < all_records


def test_empty_filter_does_not_crash():
    at = AppTest.from_file(str(APP), default_timeout=60).run()
    at.sidebar.multiselect[0].set_value([]).run()
    assert not at.exception
    assert _metrics(at)["Average Score"] == "-"


def test_hugging_face_build_runs():
    subprocess.run([sys.executable, str(PROJECT / "deployment" / "huggingface" / "prepare_space.py")],
                   check=True, capture_output=True)
    built = PROJECT / "deployment" / "hf_space_build" / "Streamlit" / "app.py"
    at = AppTest.from_file(str(built), default_timeout=60).run()
    assert not at.exception
    assert _metrics(at)["Total Records"] == "9147"
