"""Generate every diagram used in the documentation (PNG files in docs/diagrams/).

Run:  python docs/diagrams/make_diagrams.py        (needs the Graphviz 'dot' program + matplotlib)
"""
import subprocess
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch, Rectangle
from datetime import date

OUT = Path(__file__).resolve().parent
BLUE, PURPLE, CYAN, ORANGE, GREEN, GREY = "#1F4E9E", "#6B3FA0", "#12A5C4", "#F28C28", "#2E9E5B", "#F3F5F9"
NODE = f'node [fontname="Helvetica", fontsize=11, style="rounded,filled", fillcolor="{GREY}", color="{BLUE}"];'


def dot(name, body, layout="LR"):
    src = f'digraph G {{ rankdir={layout}; bgcolor="white"; {NODE} edge [fontname="Helvetica", fontsize=9, color="#555555"]; {body} }}'
    (OUT / f"{name}.dot").write_text(src)
    subprocess.run(["dot", "-Tpng", "-Gdpi=150", str(OUT / f"{name}.dot"), "-o", str(OUT / f"{name}.png")], check=True)
    (OUT / f"{name}.dot").unlink()


# ---------------------------------------------------------------- Use case diagram
dot("use_case", f'''
 node [shape=ellipse];
 teacher [label="Teacher", shape=box, fillcolor="{CYAN}", fontcolor=white];
 admin   [label="School Administrator", shape=box, fillcolor="{CYAN}", fontcolor=white];
 analyst [label="Data Team / Analyst", shape=box, fillcolor="{CYAN}", fontcolor=white];
 sched   [label="Airflow Scheduler", shape=box, fillcolor="{ORANGE}", fontcolor=white];
 subgraph cluster_sys {{ label="Student Performance Dashboard"; color="{BLUE}"; fontname="Helvetica-Bold";
   uc1 [label="UC1 View KPIs"]; uc2 [label="UC2 Filter by subject,\\nlevel and score"];
   uc3 [label="UC3 Explore performance\\nand attendance charts"]; uc4 [label="UC4 Download\\nfiltered data"];
   uc5 [label="UC5 Run cleaning\\nand build database"]; uc6 [label="UC6 Run SQL queries\\nand analysis"];
   uc7 [label="UC7 Generate charts\\nand report"]; uc8 [label="UC8 Run the pipeline\\nautomatically"]; }}
 teacher -> uc1; teacher -> uc2; teacher -> uc3; admin -> uc1; admin -> uc3; admin -> uc4; admin -> uc2;
 analyst -> uc5; analyst -> uc6; analyst -> uc7; sched -> uc8;
 uc8 -> uc5 [style=dashed, label="<<include>>"]; uc8 -> uc6 [style=dashed, label="<<include>>"]; uc8 -> uc7 [style=dashed, label="<<include>>"];
''')

# ---------------------------------------------------------------- Architecture / component / deployment
dot("architecture", f'''
 node [shape=box];
 raw [label="Raw CSV\\nstudents_performance.csv", fillcolor="#FFF1E0"];
 clean [label="1. Data cleaning\\npandas (clean_data.py)", fillcolor="#E3F4EA"];
 csv [label="Clean CSV", fillcolor="#FFF1E0"];
 db [label="2. SQL database\\nSQLite: students, subjects,\\nperformance_records + view", fillcolor="#EAE3F4", shape=cylinder];
 ana [label="3. Analysis\\npandas (analysis.py)", fillcolor="#FFF6D6"];
 vis [label="4. Visualization\\nMatplotlib / Seaborn", fillcolor="#E0EEFB"];
 app [label="5. Dashboard\\nStreamlit (app.py)", fillcolor="#FBE3E9"];
 air [label="6. Orchestration\\nApache Airflow DAG", fillcolor="#DDF3F0"];
 host [label="Hosting\\nHugging Face Space / Docker", fillcolor="#DDF3F0"];
 users [label="Teachers and\\nadministrators", shape=box, fillcolor="{CYAN}", fontcolor=white];
 raw -> clean -> csv -> db; db -> ana; db -> vis; db -> app; csv -> db [style=invis];
 rep [label="insights/*.csv, summary", shape=note, fillcolor="white"]; ana -> rep;
 vis -> png; png [label="charts/*.png", shape=note, fillcolor="white"];
 app -> host -> users;
 air -> clean [style=dashed, label="schedules"]; air -> db [style=dashed]; air -> ana [style=dashed]; air -> vis [style=dashed];
''', layout="TB")

dot("component_diagram", f'''
 node [shape=component];
 c1 [label="clean_data.py\\n(Data_cleaning)"]; c2 [label="build_database.py\\n(Sql)"]; c3 [label="run_queries.py +\\nqueries_sqlite.sql"];
 c4 [label="analysis.py\\n(DEPI_Data_Analysis)"]; c5 [label="visualization.py"]; c6 [label="app.py\\n(Streamlit)"];
 c7 [label="airflow_dag.py +\\npipeline_tasks.py"]; c8 [label="tests/ (pytest)"];
 d1 [label="students_performance_clean.csv", shape=note]; d2 [label="student_performance.db", shape=cylinder];
 c1 -> d1 [label="writes"]; c2 -> d1 [label="reads"]; c2 -> d2 [label="writes"];
 c3 -> d2 [label="reads"]; c4 -> d1 [label="reads"]; c5 -> d2 [label="reads"]; c6 -> d2 [label="reads (fallback: CSV)"];
 c7 -> c1 [style=dashed]; c7 -> c2 [style=dashed]; c7 -> c3 [style=dashed]; c7 -> c4 [style=dashed]; c7 -> c5 [style=dashed];
 c8 -> c1 [style=dotted, label="tests"]; c8 -> c6 [style=dotted];
''')

dot("deployment_diagram", f'''
 node [shape=box3d];
 subgraph cluster_dev {{ label="Developer machine / GitHub"; color="{BLUE}"; fontname="Helvetica-Bold";
   repo [label="GitHub repository\\n(source, docs, data, DB)"]; ci [label="GitHub Actions CI\\npipeline + pytest"]; }}
 subgraph cluster_airflow {{ label="Airflow server (optional)"; color="{PURPLE}"; fontname="Helvetica-Bold";
   sch [label="Airflow scheduler\\nstudent_performance_pipeline\\n@daily"]; files [label="Project files\\nCSV + SQLite DB", shape=cylinder]; }}
 subgraph cluster_host {{ label="Hosting"; color="{GREEN}"; fontname="Helvetica-Bold";
   hf [label="Hugging Face Space\\nStreamlit app"]; dk [label="or Docker container\\nport 8501"]; }}
 browser [label="User browser", shape=box, fillcolor="{CYAN}", fontcolor=white];
 repo -> ci [label="push"]; repo -> sch [label="deploy DAG"]; sch -> files [label="refresh data"];
 repo -> hf [label="upload build folder"]; repo -> dk [label="docker build"]; hf -> browser [label="HTTPS"]; dk -> browser [label="HTTP"];
''')


# ---------------------------------------------------------------- ERD matching the real schema (includes attendance_imputed)
dot("erd_current", f'''
 node [shape=plaintext];
 students [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" BGCOLOR="#F3F5F9">
   <TR><TD BGCOLOR="{BLUE}"><FONT COLOR="white"><B>students</B></FONT></TD></TR>
   <TR><TD ALIGN="LEFT" PORT="pk"><B>PK</B> student_id : TEXT</TD></TR><TR><TD ALIGN="LEFT">name : TEXT NOT NULL</TD></TR></TABLE>>];
 subjects [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" BGCOLOR="#F3F5F9">
   <TR><TD BGCOLOR="{BLUE}"><FONT COLOR="white"><B>subjects</B></FONT></TD></TR>
   <TR><TD ALIGN="LEFT" PORT="pk"><B>PK</B> subject_id : INTEGER</TD></TR><TR><TD ALIGN="LEFT">subject_name : TEXT UNIQUE NOT NULL</TD></TR></TABLE>>];
 rec [label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="4" BGCOLOR="#F3F5F9">
   <TR><TD BGCOLOR="{PURPLE}"><FONT COLOR="white"><B>performance_records</B></FONT></TD></TR>
   <TR><TD ALIGN="LEFT"><B>PK</B> record_id : INTEGER</TD></TR>
   <TR><TD ALIGN="LEFT" PORT="s"><B>FK</B> student_id : TEXT</TD></TR>
   <TR><TD ALIGN="LEFT" PORT="u"><B>FK</B> subject_id : INTEGER</TD></TR>
   <TR><TD ALIGN="LEFT">score : REAL</TD></TR><TR><TD ALIGN="LEFT">date : TEXT (YYYY-MM-DD)</TD></TR>
   <TR><TD ALIGN="LEFT">attendance : REAL</TD></TR><TR><TD ALIGN="LEFT">attendance_imputed : INTEGER (0/1)</TD></TR>
   <TR><TD ALIGN="LEFT">performance : TEXT (High/Medium/Low)</TD></TR>
   <TR><TD ALIGN="LEFT"><I>UNIQUE (student_id, subject_id, date)</I></TD></TR></TABLE>>];
 students:pk -> rec:s [arrowtail=tee, arrowhead=crow, dir=both, label="1 : N"];
 subjects:pk -> rec:u [arrowtail=tee, arrowhead=crow, dir=both, label="1 : N"];
''')

# ---------------------------------------------------------------- DFD
dot("dfd_level0", f'''
 node [shape=box];
 ext1 [label="Data source\\n(raw student CSV)", fillcolor="{ORANGE}", fontcolor=white];
 ext2 [label="Teachers /\\nAdministrators", fillcolor="{CYAN}", fontcolor=white];
 p [label="0\\nStudent Performance\\nDashboard System", shape=circle, fillcolor="#E0EEFB", width=2.2];
 ext1 -> p [label="raw records"]; p -> ext2 [label="KPIs, charts,\\nfiltered data, reports"]; ext2 -> p [label="filter choices"];
''')

dot("dfd_level1", f'''
 node [shape=circle, width=1.5];
 ext1 [label="Raw CSV", shape=box, fillcolor="{ORANGE}", fontcolor=white];
 ext2 [label="Teacher /\\nAdmin", shape=box, fillcolor="{CYAN}", fontcolor=white];
 p1 [label="1.0\\nClean and\\ncategorize"]; p2 [label="2.0\\nLoad into\\nSQL DB"]; p3 [label="3.0\\nQuery and\\nanalyze"]; p4 [label="4.0\\nVisualize"]; p5 [label="5.0\\nServe\\ndashboard"];
 d1 [label="D1 Clean CSV", shape=cds]; d2 [label="D2 SQLite DB", shape=cylinder]; d3 [label="D3 Insights\\nand charts", shape=cds];
 ext1 -> p1 [label="raw rows"]; p1 -> d1 [label="clean rows"]; d1 -> p2; p2 -> d2 [label="3 tables + view"];
 d2 -> p3 [label="records"]; p3 -> d3 [label="KPIs, query results"]; d2 -> p4; p4 -> d3 [label="PNG charts"];
 d2 -> p5 [label="view"]; ext2 -> p5 [label="filters"]; p5 -> ext2 [label="dashboard"];
''')

# ---------------------------------------------------------------- State diagram (a record's life) + Activity + Class
dot("state_diagram", f'''
 node [shape=ellipse];
 start [label="", shape=circle, width=0.2, style=filled, fillcolor=black];
 end [label="", shape=doublecircle, width=0.2, style=filled, fillcolor=black];
 s1 [label="Raw"]; s2 [label="Standardized\\n(nulls, ids, names,\\nsubjects, formats)"]; s3 [label="Valid\\n(score, date parsed)"];
 s4 [label="Categorized\\n(High/Medium/Low)"]; s5 [label="Stored in\\nSQL database"]; s6 [label="Analyzed and\\nvisualized"]; rej [label="Rejected\\n(no id/name/score/date,\\nor duplicate)"];
 start -> s1; s1 -> s2 [label="clean text"]; s2 -> s3 [label="parse + range check"]; s2 -> rej [label="missing key field"];
 s3 -> rej [label="duplicate"]; s3 -> s4 [label="apply bands"]; s4 -> s5 [label="import"]; s5 -> s6 [label="query / chart"]; s6 -> end; rej -> end;
''')

dot("activity_diagram", f'''
 node [shape=box];
 start [label="", shape=circle, width=0.2, style=filled, fillcolor=black];
 end [label="", shape=doublecircle, width=0.2, style=filled, fillcolor=black];
 a1 [label="Load raw CSV as text"]; a2 [label="Replace placeholders with nulls"]; a3 [label="Fix ids, names, subjects"];
 a4 [label="Convert score, attendance, dates"]; a5 [label="Remove duplicates"]; a6 [label="Assign performance level"];
 a7 [label="Save clean CSV"]; a8 [label="Build SQLite DB"]; dec [label="Checks pass?", shape=diamond, fillcolor="#FFF6D6"];
 a9 [label="Run queries, analysis, charts"]; a10 [label="Launch Streamlit dashboard"]; a11 [label="Stop and report error", fillcolor="#FBE3E9"];
 start -> a1 -> a2 -> a3 -> a4 -> a5 -> a6 -> a7 -> a8 -> dec; dec -> a9 [label="yes"]; dec -> a11 [label="no"]; a9 -> a10 -> end; a11 -> end;
''', layout="TB")

dot("class_diagram", f'''
 node [shape=record, fillcolor="white"];
 Student [label="{{Student|+ student_id : str (PK)\\l+ name : str\\l|}}"];
 Subject [label="{{Subject|+ subject_id : int (PK)\\l+ subject_name : str (unique)\\l|}}"];
 Rec [label="{{PerformanceRecord|+ record_id : int (PK)\\l+ student_id : str (FK)\\l+ subject_id : int (FK)\\l+ score : float\\l+ date : date\\l+ attendance : float\\l+ attendance_imputed : bool\\l+ performance : High/Medium/Low\\l|+ categorize(score)\\l}}"];
 Clean [label="{{DataCleaner (clean_data.py)|+ RAW_CSV, CLEAN_CSV\\l|+ clean(df)\\l+ categorize(score)\\l+ main()\\l}}"];
 Db [label="{{DatabaseBuilder (build_database.py)|+ SCHEMA\\l|+ main()\\l}}"];
 Ana [label="{{Analyzer (analysis.py)|+ DEFAULT_INPUT\\l|+ load_data()\\l+ analyze(df)\\l+ describe_corr(r)\\l}}"];
 Viz [label="{{Visualizer (visualization.py)|+ CHARTS : dict\\l|+ load_data()\\l+ save_all(df)\\l}}"];
 Dash [label="{{Dashboard (app.py)|+ filters : subject, level, score\\l|+ load_data()\\l}}"];
 Student -> Rec [label="1 .. *", arrowhead=none]; Subject -> Rec [label="1 .. *", arrowhead=none];
 Clean -> Rec [style=dashed, label="creates rows"]; Db -> Student [style=dashed]; Db -> Subject [style=dashed];
 Ana -> Rec [style=dashed, label="reads"]; Viz -> Rec [style=dashed]; Dash -> Rec [style=dashed];
''', layout="TB")

# ---------------------------------------------------------------- Sequence diagrams (matplotlib)
def sequence(name, title, actors, msgs):
    n = len(actors)
    fig, ax = plt.subplots(figsize=(1.9 * n + 1, 0.55 * len(msgs) + 2.2))
    ax.set_xlim(0, n); ax.set_ylim(0, len(msgs) + 2); ax.axis("off")
    ax.set_title(title, fontsize=12, fontweight="bold", color=BLUE)
    for i, a in enumerate(actors):
        x = i + 0.5
        ax.add_patch(FancyBboxPatch((x - 0.42, len(msgs) + 1.1), 0.84, 0.7, boxstyle="round,pad=0.02", fc=BLUE, ec=BLUE))
        ax.text(x, len(msgs) + 1.45, a, ha="center", va="center", color="white", fontsize=8.5, fontweight="bold")
        ax.plot([x, x], [0.2, len(msgs) + 1.1], color="#999999", lw=1, ls="--")
    for k, (s, t, label, dashed) in enumerate(msgs):
        y = len(msgs) - k + 0.3
        xs, xt = s + 0.5, t + 0.5
        ax.annotate("", xy=(xt, y), xytext=(xs, y), arrowprops=dict(arrowstyle="->", lw=1.3, color=ORANGE if dashed else "#222222",
                    ls="--" if dashed else "-", shrinkA=0, shrinkB=0))
        ax.text((xs + xt) / 2, y + 0.1, f"{k+1}. {label}", ha="center", va="bottom", fontsize=7.8)
    fig.tight_layout(); fig.savefig(OUT / f"{name}.png", dpi=150); plt.close(fig)

sequence("sequence_dashboard", "Sequence: user opens and filters the dashboard",
         ["User", "Browser", "Streamlit app.py", "SQLite DB", "CSV (fallback)"],
         [(0, 1, "open dashboard URL", False), (1, 2, "HTTP request", False), (2, 3, "SELECT * FROM v_student_performance", False),
          (3, 2, "records (DataFrame)", True), (2, 4, "read CSV only if DB is missing", False), (2, 1, "KPIs, tabs, charts", True),
          (0, 1, "choose subject / level / score range", False), (1, 2, "rerun with filters", False), (2, 2, "filter DataFrame, recompute KPIs", False),
          (2, 1, "updated charts and table", True), (0, 1, "click Download Filtered Data", False), (1, 0, "students_filtered.csv", True)])

sequence("sequence_pipeline", "Sequence: Airflow runs the data pipeline",
         ["Airflow", "clean_data.py", "build_database.py", "queries / analysis / charts", "validate_outputs"],
         [(0, 1, "trigger task 1", False), (1, 1, "clean raw CSV, write clean CSV", False), (1, 0, "success", True),
          (0, 2, "trigger task 2", False), (2, 2, "rebuild 3 tables + view from clean CSV", False), (2, 0, "success", True),
          (0, 3, "trigger 3 parallel tasks", False), (3, 3, "write query_results, insights, charts", False), (3, 0, "success", True),
          (0, 4, "trigger validation", False), (4, 4, "compare CSV, DB and KPI row counts", False), (4, 0, "pass / fail", True)])

# ---------------------------------------------------------------- Wireframes
def wireframe():
    fig, ax = plt.subplots(figsize=(12, 7.2)); ax.set_xlim(0, 120); ax.set_ylim(0, 72); ax.axis("off")
    def box(x, y, w, h, label="", fc="white", ec="#444444", fs=8, bold=False, color="black"):
        ax.add_patch(Rectangle((x, y), w, h, fc=fc, ec=ec, lw=1.1))
        if label: ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", color=color)
    box(1, 1, 118, 70, fc="#FAFAFA")
    box(1, 64, 118, 7, "Student Performance Dashboard   (title + data source caption)", fc=BLUE, fs=11, bold=True, color="white")
    box(3, 3, 24, 59, fc="#EEF1F7"); ax.text(15, 59, "Dashboard Filters", ha="center", fontsize=9, fontweight="bold")
    for i, lab in enumerate(["Select Subjects (multiselect)", "Performance Level (multiselect)", "Score Range (slider)", "[x] Attendance: original values only"]):
        box(5, 51 - i * 10, 20, 7, lab, fs=7)
    ax.text(40, 59.5, "Key Performance Indicators", fontsize=9, fontweight="bold")
    for i, lab in enumerate(["Total Students", "Total Records", "Average Score", "Average Attendance (%)"]):
        box(30 + i * 22, 49, 20, 8, lab + "\n<value>", fs=7.5, fc="#E0EEFB")
    for i, lab in enumerate(["Overview", "Relationships", "Data"]):
        box(30 + i * 14, 42, 13, 4.5, lab, fs=8, fc=("white" if i else "#FBE3E9"), bold=(i == 0))
    box(30, 20, 43, 20, "Records per Performance Level\n(bar chart)", fs=8)
    box(75, 20, 43, 20, "Average Attendance by\nPerformance Level (bar chart)", fs=8)
    box(30, 4, 88, 14, "Average Score by Subject (bar chart)   |   Relationships tab: Attendance vs Score scatter + correlation   |   Data tab: table + Download button", fs=7.5)
    ax.text(60, 69.2, "", fontsize=1)
    fig.tight_layout(); fig.savefig(OUT / "wireframe_dashboard.png", dpi=150); plt.close(fig)
wireframe()

# ---------------------------------------------------------------- Gantt chart (DEPI deadlines)
def gantt():
    tasks = [("Project planning and management", date(2026, 10, 2), date(2026, 10, 16), BLUE),
             ("Lecturer review / proposal approval", date(2026, 10, 9), date(2026, 10, 16), PURPLE),
             ("Requirements gathering", date(2026, 10, 9), date(2026, 10, 16), CYAN),
             ("System analysis and design (ERD, diagrams)", date(2026, 10, 9), date(2026, 11, 6), ORANGE),
             ("M1 Data cleaning (Person 1)", date(2026, 10, 12), date(2026, 10, 30), GREEN),
             ("M2 SQL database and queries (Person 2)", date(2026, 10, 19), date(2026, 11, 10), GREEN),
             ("M2b Analysis and insights (Person 3)", date(2026, 10, 26), date(2026, 11, 14), GREEN),
             ("M3 Visualization (Person 4)", date(2026, 11, 2), date(2026, 11, 20), GREEN),
             ("M3 Streamlit dashboard (Person 5)", date(2026, 11, 9), date(2026, 11, 25), GREEN),
             ("Airflow DAG and deployment (Person 6)", date(2026, 11, 16), date(2026, 11, 30), GREEN),
             ("Testing and quality assurance", date(2026, 11, 16), date(2026, 12, 2), PURPLE),
             ("Final report, slides and presentation", date(2026, 11, 23), date(2026, 12, 4), ORANGE)]
    fig, ax = plt.subplots(figsize=(11, 5.4))
    for i, (n, s, e, c) in enumerate(tasks[::-1]):
        ax.barh(i, (e - s).days, left=mdates.date2num(s), color=c, height=0.55)
        ax.text(mdates.date2num(e) + 0.4, i, f"{s:%d %b} - {e:%d %b}", va="center", fontsize=7)
    ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t[0] for t in tasks[::-1]], fontsize=8)
    ax.xaxis_date(); ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b")); ax.xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=0, interval=1))
    plt.setp(ax.get_xticklabels(), rotation=60, fontsize=7); ax.grid(axis="x", alpha=.3)
    for d, lab in [(date(2026, 10, 16), "DEPI: planning/requirements"), (date(2026, 11, 6), "DEPI: design"), (date(2026, 11, 30), "DEPI: implementation"), (date(2026, 12, 4), "DEPI: final")]:
        ax.axvline(mdates.date2num(d), color="#C0392B", lw=0.9, ls="--")
    ax.set_xlim(mdates.date2num(date(2026, 9, 30)), mdates.date2num(date(2026, 12, 14)))
    ax.set_title("Project plan (Gantt) - red dashed lines are the DEPI deadlines", fontsize=10, color=BLUE, fontweight="bold")
    fig.tight_layout(); fig.savefig(OUT / "gantt_chart.png", dpi=150); plt.close(fig)
gantt()
print("diagrams written to", OUT)
