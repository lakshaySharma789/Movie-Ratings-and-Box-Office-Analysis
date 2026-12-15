# Software Requirements Specification: Movie Ratings and Box-Office Analysis

## 1. Introduction
### 1.1 Purpose
Specify what the Movie Ratings and Box-Office Analysis system must do: generate, clean, model, query, analyse and present movie rating/budget/revenue data so the 5 business questions in `docs/00_Problem_Statement.md` are answered with verified numbers.
### 1.2 Scope
A local analytics pipeline (Python + SQLite/Oracle SQL) with Power BI, Excel and Streamlit presentation routes. No web service, login or real-time data.
### 1.3 Definitions
Profit = revenue − budget (only where both > 0). ROI = profit / budget. Known money = a value > 0; zero/missing budget or revenue means unknown. Multi-genre movie = a movie with more than one genre in its pipe-separated genre list.

## 2. Overall description
### 2.1 Users
- **Student/analyst:** runs the pipeline, checks tests, presents findings.
- **Faculty evaluator:** reads docs/report, checks acceptance criteria and Git history.
- **Business reader (studio/platform):** reads KPIs, charts and dashboards to compare genres, years and budget bands.
### 2.2 Assumptions
Ratings are on a 0–10 scale; money is in USD, not inflation-adjusted; one row per movie in cleaned data; synthetic data demonstrates method only.
### 2.3 Constraints
Deliverables are committed to Git, including generated charts (PNG), the Excel workbook, PDF reports and the SQLite database; each binary deliverable has a committed generation script so it can be rebuilt. SQLite is used locally, Oracle scripts are provided in sql/oracle/; the native Power BI .pbix is assembled in Power BI Desktop from the committed package.

## 3. Functional requirements
| ID | Requirement | Priority |
|---|---|---|
| FR1 | Generate a deterministic synthetic raw dataset (~600 movies, 2000–2024, fixed seed) with documented injected quality problems | High |
| FR2 | Clean raw data with explicit rules, a data-quality log (issue, rule, rows affected), and quarantine — never silently drop — invalid rows | High |
| FR3 | Explode multi-genre movies into a movie–genre bridge; count once at movie level, once per genre at genre level | High |
| FR4 | Provide a star schema (fact + dimensions + bridge) with PK/FK/CHECK constraints for SQLite and Oracle notes | High |
| FR5 | Load cleaned data into SQLite and run 7+ SQL queries (JOIN, GROUP BY, CASE, LAG window) answering BQ1–BQ5, saving CSV results | High |
| FR6 | Compute KPIs to `reports/kpis.json` and produce at least 4 labelled SVG charts | High |
| FR7 | Provide a Jupyter notebook with explanation before every code cell and number-cited insights | Medium |
| FR8 | Provide a Streamlit app with genre/year/rating filters, 4 KPI cards and 3 charts | Medium |
| FR9 | Provide Power BI model/report guides with DAX measures and a 3-page layout | Medium |
| FR10 | Provide an Excel Power Query/pivot/dashboard guide with pivot-style CSV summaries and cross-check formulas | Medium |
| FR11 | Automated tests print PASS/FAIL, save `reports/test_results.csv`, and exit non-zero on failure | High |
| FR12 | README and final report use only real computed numbers | High |

## 4. Non-functional requirements
| ID | Requirement | How it is measured |
|---|---|---|
| NFR1 | Reproducibility: same seed → identical raw CSV | Re-run `01_generate_data.py`; row count and file hash unchanged |
| NFR2 | Correctness: Python and SQL totals agree | The test suite compares Python vs SQL revenue/profit totals (tolerance 0.01) |
| NFR3 | Auditability: every cleaning rule counted | `data_quality_log.csv` has one row per issue with rows_affected |
| NFR4 | Performance: full pipeline runs locally in under 2 minutes | Time `01→02→03→04→tests` on a student laptop |
| NFR5 | Portability: SQL runs on SQLite; Oracle changes listed | Comments in `sql/schema.sql` and `sql/queries.sql` |
| NFR6 | Readability: charts have titles/axis labels; docs use plain language | Visual check of the 4 SVG charts and docs |

## 5. Data requirements
Raw table `movies_raw`: movie_id, title, release_date, release_year, genres (pipe-separated), director, country, language, runtime_min, budget_usd, revenue_usd, rating, votes. Cleaned tables: `movies_clean` (one row per movie, derived profit/roi/rating_band/budget_band) and `movie_genres` (movie_id, genre). Required fields after cleaning: movie_id, title, release_year, rating in [0,10]. See `docs/Data_Dictionary.md`.

## 6. Acceptance criteria
From the ABES project list for Project 22, plus pipeline checks:
- Genre-level rating and revenue are correct; averages for 3 genres verified by independent recomputation.
- Multi-genre handling is documented and implemented via the bridge table.
- Top 10 movies by profit are shown (SQL, charts, notebook, report).
- Missing budget, multiple genres and zero revenue test cases are handled explicitly.
- All pipeline tests PASS; Python total equals SQL total; every fact row has matching dimension rows.
- Git history shows one commit per step.
