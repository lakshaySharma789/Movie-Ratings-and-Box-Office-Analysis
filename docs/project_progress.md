# Project Progress

Built step by step, one Git commit per step (see `git log`).

| Phase | Deliverable | Location |
|---|---|---|
| Definition | Problem statement, objectives, business questions, KPI definitions | `docs/00_Problem_Statement.md` |
| Planning | Synopsis, SRS | `docs/01_Synopsis.md`, `docs/02_SRS.md` |
| Data | Synthetic dataset (seed 42), data dictionary | `data/raw/`, `docs/Data_Dictionary.md` |
| Cleaning | Cleaning script, quality log, quarantine | `src/02_clean_data.py`, `reports/data_quality_log.csv` |
| Modelling | Star schema, ER diagram | `sql/schema.sql`, `assets/diagrams/` |
| SQL | Load script, 8 queries, analytical views, Oracle package | `src/03_load_and_query.py`, `sql/` |
| Analysis | KPIs, charts, notebook | `reports/kpis.json`, `assets/charts/`, `notebooks/` |
| Dashboards | Streamlit (10 pages), Power BI package, Excel workbook | `app/`, `powerbi/`, `excel/` |
| Quality | Tests, reconciliation | `tests/`, `reports/reconciliation_report.csv` |
| Reporting | README, final report, PDF reports, viva questions | `README.md`, `docs/`, `reports/` |
| Submission | Submission datasets and zip package | `submission_data/`, repo-root zip |

Current state: 594 movies analysed, 17/17 tests passing, Python and SQL
totals reconciled. Remaining manual items: record the demo video and
capture dashboard screenshots from the running app.
