# 5. Implementation (Source Code & Execution)

## 5.1 Source Code

| Quality item | How it is done |
|---|---|
| Structured and commented code | One folder per milestone; every script starts with a docstring (purpose, how to run, inputs, outputs); non-obvious choices are explained in comments (for example why attendance charts ignore median-filled values) |
| Coding standards and naming | PEP 8 style, `snake_case` for functions and columns, constants in `UPPER_CASE`, explicit column names in every SQL statement |
| Modular code and reusability | Chart functions in `visualization.py` are used by the script, the notebook and could be used by the dashboard; cleaning is one `clean(df)` function used by the script, the Airflow DAG and the tests; `pipeline_tasks.py` holds the pipeline steps |
| Security and error handling | Scripts stop with a clear message if an input file is missing; the dashboard catches loading errors and shows them instead of crashing; `analysis.py` rejects out-of-range values; SQL uses parameterized inserts; no credentials in the repository |

## 5.2 Version Control & Collaboration

* **Repository:** one GitHub repository per team on the company organization account (not a personal account). The team leader uploads the files; all members are added as collaborators.
* **Branching strategy:** feature branching. `main` always works; each person works on a branch named after the milestone (`feature/cleaning`, `feature/sql`, `feature/analysis`, `feature/visualization`, `feature/dashboard`, `feature/airflow-deployment`, `docs/final-report`) and opens a pull request to `main`; another member reviews it.
* **Commit history and documentation:** short imperative commit messages (`Add attendance heatmap`, `Fix date parsing for dd.mm.yyyy`); pull request descriptions say what changed and how it was tested.
* **CI/CD:** `.github/workflows/ci.yml` runs the pipeline and `pytest` on every push and pull request. The Hugging Face Space and Docker image are built from the same files (see deployment guide).

## 5.3 Deployment & Execution

The README in the project root contains the installation steps, system requirements, configuration, execution guide and the deployment link. Short version:

```bash
pip install -r requirements.txt
python Data_cleaning/clean_data.py
python Sql/build_database.py
python Sql/run_queries.py
python DEPI_Data_Analysis_Deliverables/analysis.py
python Visualizations/visualization.py
streamlit run Streamlit/app.py
```

or run every step but the dashboard with one command: `python airflow/pipeline_tasks.py`.

* **Executable files:** the project is a Python application, so no `.exe/.jar/.apk` is produced; the packaged form is the Docker image (`Dockerfile`).
* **Deployed app:** Hugging Face Space (link to be added by the team after deployment: `https://huggingface.co/spaces/<your-account>/<space-name>`).
