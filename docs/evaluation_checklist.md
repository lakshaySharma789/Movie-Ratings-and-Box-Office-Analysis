# Evaluation Checklist

Project: Movie Ratings and Box-Office Analysis (ABES Project 22).
Acceptance criteria from the project list, and where each is evidenced.

| # | Criterion | Status | Evidence |
|---|---|---|---|
| 1 | Problem statement and KPI definitions | Done | `docs/00_Problem_Statement.md` |
| 2 | Synopsis and SRS | Done | `docs/01_Synopsis.md`, `docs/02_SRS.md` |
| 3 | Dataset with documented source | Done (synthetic, labelled) | `data/README.md`, `docs/public_datasets_review.md` |
| 4 | Python cleaning script with quality log | Done | `src/02_clean_data.py`, `reports/data_quality_log.csv` |
| 5 | Missing budget handled | Done | 40 missing + 15 zero budgets → unknown, excluded from profit |
| 6 | Zero revenue handled | Done | 35 zero + 10 missing revenues → unknown |
| 7 | Multiple genres per movie documented | Done | Bridge table; 304 multi-genre movies, 925 bridge rows |
| 8 | ER / star-schema diagram | Done | `assets/diagrams/`, `docs/ER_Diagram.md` |
| 9 | Oracle SQL scripts (DDL, load, queries, views) | Done | `sql/oracle/`, `sql/views/` |
| 10 | Genre-level rating and revenue correct | Done | SQL Q1 + independent recomputation in tests |
| 11 | Averages verified manually for 3 genres | Done | Drama, Animation, Action in `tests/test_pipeline.py` |
| 12 | Top 10 movies by profit shown | Done | README, SQL Q3, chart `assets/charts/04_top10_profit.png` |
| 13 | Power BI dashboard package with slicers/drill-down | Done as package | `powerbi/` datasets, DAX, theme, setup + report guides |
| 14 | Excel dashboard | Done | `excel/movie_analysis_dashboard.xlsx` |
| 15 | Streamlit dashboard | Done | `app/streamlit_app.py`, 10 pages |
| 16 | Data-quality report | Done | `docs/data_quality_report.md` |
| 17 | Insights summary | Done | `docs/insights_summary.md` |
| 18 | Tests pass, Python totals = SQL totals | Done | 17/17 tests, `reports/reconciliation_report.csv` |
| 19 | README and final report | Done | `README.md`, `docs/final_report.md`, PDF in `reports/` |
| 20 | GitHub repository, commit per step | Done locally | One descriptive commit per build step |
| 21 | Demo video | To record | Guide in README; link placeholder to fill |
| 22 | Dashboard screenshots | To capture | `assets/screenshots/README.md` instructions |
