# SQL Query Results

Exported by `python Sql/run_queries.py` from `Sql/queries_sqlite.sql` (database: `Sql/student_performance.db`). Full results are in `Sql/query_results/*.csv`; this page shows the first 15 rows of each.

## top_performers_by_subject

Top 3 students in every subject, ranked by their average score in that subject.

```sql
SELECT subject, rank, student_id, name, avg_score, records
FROM (
    SELECT subject, student_id, name,
           ROUND(AVG(score), 2) AS avg_score,
           COUNT(*) AS records,
           ROW_NUMBER() OVER (PARTITION BY subject ORDER BY AVG(score) DESC, COUNT(*) DESC, student_id) AS rank
    FROM v_student_performance
    GROUP BY subject, student_id, name
)
WHERE rank <= 3
ORDER BY subject, rank;
```

Rows returned: **36**

| subject          |   rank | student_id   | name                   |   avg_score |   records |
|:-----------------|-------:|:-------------|:-----------------------|------------:|----------:|
| Arabic           |      1 | S2024933     | Karim Metwally Elsayed |       100   |         3 |
| Arabic           |      2 | S2024579     | Tarek Shehata Hassan   |       100   |         2 |
| Arabic           |      3 | S2023951     | Rana Rizk Mahmoud      |       100   |         1 |
| Biology          |      1 | S2023617     | Toka Ragab Elsayed     |       100   |         2 |
| Biology          |      2 | S2024547     | Moaz Hassan Magdy      |       100   |         1 |
| Biology          |      3 | S2024952     | Jana Darwish Zaki      |       100   |         1 |
| Chemistry        |      1 | S2023492     | Samy Ali Ragab         |       100   |         1 |
| Chemistry        |      2 | S2023533     | Ahmed Taha Ahmed       |       100   |         1 |
| Chemistry        |      3 | S2024043     | Fatma Badawy Mostafa   |       100   |         1 |
| Computer Science |      1 | S2023890     | Omar Morsi Fathy       |       100   |         2 |
| Computer Science |      2 | S2023951     | Rana Rizk Mahmoud      |       100   |         2 |
| Computer Science |      3 | S2023950     | Yasmin Sabry Farouk    |        99   |         1 |
| Data Warehousing |      1 | S2023881     | Moaz Abdelrahman Rizk  |       100   |         2 |
| Data Warehousing |      2 | S2024352     | Nermine Sabry Younis   |       100   |         1 |
| Data Warehousing |      3 | S2024559     | Sara Ibrahim Mansour   |        99.8 |         1 |

## attendance_trend_by_month

Attendance trend: average attendance per month (original values only).

```sql
SELECT strftime('%Y-%m', date) AS month,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY month
ORDER BY month;
```

Rows returned: **7**

| month   |   records |   avg_attendance |
|:--------|----------:|-----------------:|
| 2025-10 |      2207 |            85.36 |
| 2025-12 |      2168 |            85.53 |
| 2026-01 |        10 |            84.02 |
| 2026-02 |      2158 |            85.17 |
| 2026-03 |       172 |            84.83 |
| 2026-04 |      2013 |            85.17 |
| 2026-05 |         7 |            80.39 |

## attendance_trend_by_subject

Attendance by subject (original values only), highest first.

```sql
SELECT subject,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY subject
ORDER BY avg_attendance DESC;
```

Rows returned: **12**

| subject          |   records |   avg_attendance |
|:-----------------|----------:|-----------------:|
| Economics        |       774 |            85.78 |
| Physics          |       761 |            85.62 |
| Computer Science |       690 |            85.51 |
| Arabic           |       747 |            85.38 |
| Database Systems |       718 |            85.37 |
| Biology          |       713 |            85.34 |
| English          |       703 |            85.33 |
| Mathematics      |       720 |            85.23 |
| Data Warehousing |       712 |            85.17 |
| History          |       706 |            85.02 |
| Chemistry        |       762 |            84.95 |
| Statistics       |       729 |            84.83 |

## average_score_by_month

Average score per month (only months that have records appear).

```sql
SELECT strftime('%Y-%m', date) AS month,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score
FROM v_student_performance
GROUP BY month
ORDER BY month;
```

Rows returned: **7**

| month   |   records |   avg_score |
|:--------|----------:|------------:|
| 2025-10 |      2334 |       70.78 |
| 2025-12 |      2294 |       70.39 |
| 2026-01 |        10 |       77.21 |
| 2026-02 |      2280 |       70.55 |
| 2026-03 |       184 |       71.39 |
| 2026-04 |      2138 |       70.23 |
| 2026-05 |         7 |       71.8  |

## average_score_by_subject



```sql
SELECT subject,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
GROUP BY subject
ORDER BY avg_score DESC;
```

Rows returned: **12**

| subject          |   records |   avg_score |   avg_attendance |
|:-----------------|----------:|------------:|-----------------:|
| History          |       749 |       74.88 |            85.08 |
| Arabic           |       793 |       74.47 |            85.42 |
| English          |       743 |       73.47 |            85.37 |
| Computer Science |       726 |       73.25 |            85.54 |
| Biology          |       755 |       72.16 |            85.38 |
| Economics        |       830 |       71.53 |            85.8  |
| Database Systems |       753 |       70.89 |            85.4  |
| Data Warehousing |       751 |       69.21 |            85.21 |
| Chemistry        |       812 |       67.6  |            85.02 |
| Statistics       |       775 |       67.38 |            84.9  |
| Mathematics      |       764 |       66.06 |            85.27 |
| Physics          |       796 |       65.82 |            85.64 |

## performance_distribution



```sql
SELECT performance,
       COUNT(*) AS records,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM v_student_performance), 2) AS percentage
FROM v_student_performance
GROUP BY performance
ORDER BY CASE performance WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;
```

Rows returned: **3**

| performance   |   records |   percentage |
|:--------------|----------:|-------------:|
| High          |      2255 |        24.39 |
| Medium        |      5019 |        54.28 |
| Low           |      1973 |        21.34 |

## attendance_by_performance_level

Average attendance per performance level (original values only).

```sql
SELECT performance,
       COUNT(*) AS records,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
WHERE attendance_imputed = 0
GROUP BY performance
ORDER BY CASE performance WHEN 'High' THEN 1 WHEN 'Medium' THEN 2 ELSE 3 END;
```

Rows returned: **3**

| performance   |   records |   avg_attendance |
|:--------------|----------:|-----------------:|
| High          |      2131 |            87.7  |
| Medium        |      4761 |            85.29 |
| Low           |      1843 |            82.55 |

## students_at_risk

Students with at least 3 records, an average score below 60 and average attendance below 80.

```sql
SELECT student_id, name,
       COUNT(*) AS records,
       ROUND(AVG(score), 2) AS avg_score,
       ROUND(AVG(attendance), 2) AS avg_attendance
FROM v_student_performance
GROUP BY student_id, name
HAVING COUNT(*) >= 3 AND AVG(score) < 60 AND AVG(attendance) < 80
ORDER BY avg_score ASC;
```

Rows returned: **60**

| student_id   | name                   |   records |   avg_score |   avg_attendance |
|:-------------|:-----------------------|----------:|------------:|-----------------:|
| S2024259     | Rana Mahmoud Rizk      |         8 |       41.53 |            72.05 |
| S2023313     | Farida Said Sabry      |        10 |       42.53 |            79.44 |
| S2023203     | Mahmoud Othman Saad    |        11 |       43.59 |            71.22 |
| S2023666     | Mostafa Magdy Darwish  |         8 |       45.83 |            77.04 |
| S2024906     | Farida Zaki Sabry      |        10 |       46.06 |            68.39 |
| S2024554     | Moaz Mostafa Abdelaziz |         8 |       46.15 |            63.94 |
| S2023681     | Farida Hamdy Abdelaziz |         8 |       48.04 |            74.3  |
| S2024093     | Mazen Taha Taha        |        13 |       48.64 |            74.2  |
| S2023717     | Kareem Ismail Mahmoud  |         7 |       49.06 |            79.19 |
| S2024738     | Seif Said Hamdy        |         7 |       50.13 |            78.6  |
| S2023826     | Khaled Younis Mansour  |         9 |       50.52 |            68.99 |
| S2023537     | Hana Zaki Shaker       |        11 |       50.73 |            79.59 |
| S2023115     | Sherif Barakat Khalil  |        12 |       50.89 |            61.76 |
| S2023247     | Esraa Mahmoud Fouad    |         9 |       51.49 |            68.96 |
| S2023263     | Reem Rizk Elsayed      |         9 |       51.61 |            76.33 |
