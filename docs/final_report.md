# Final Report: Movie Ratings and Box-Office Analysis

## Abstract
This project analyses how genre, release year, budget and audience rating relate to box-office revenue and profit, using a clearly labelled synthetic dataset modelled on TMDB/IMDb-style fields (594 cleaned movies, 2000–2024). A reproducible Python pipeline generates, cleans, models (SQLite star schema, Oracle differences noted), queries and charts the data, with Power BI, Excel and Streamlit presentation routes. Average rating is 6.83; total known profit is USD 89,334,802,878 across 494 movies with known budget and revenue, 87.7% of which were profitable. Drama is the highest-rated genre and Animation leads total genre revenue. All 17 pipeline tests pass, including independent manual verification of genre averages for 3 genres.

## Problem
Studios and platforms must decide which kinds of movies to fund, yet ratings, budgets and revenue data are scattered, incomplete and inconsistent. The project answers five business questions: (BQ1) which genres rate and earn best; (BQ2) how revenue/profit/rating trend by year; (BQ3) the top 10 movies by profit; (BQ4) whether higher-rated movies earn more; (BQ5) how profitability varies by budget band. Objectives, KPI definitions and handling rules are in `docs/00_Problem_Statement.md`; requirements and acceptance criteria in `docs/02_SRS.md`.

## Data and cleaning
The raw data (`data/raw/movies_raw.csv`) is synthetic, generated with fixed seed 42 by `src/01_generate_data.py`, with invented titles/directors and deliberately injected quality problems. Cleaning (`src/02_clean_data.py`) applies explicit counted rules and quarantines invalid rows instead of silently dropping them. Zero/missing budget or revenue is treated as unknown money: the movie is retained but excluded from profit/ROI. Multi-genre movies are exploded into a bridge table and count once at movie level, once per genre at genre level.

### Data-quality log (`reports/data_quality_log.csv`)
| issue | rule_applied | rows_affected |
|---|---|---|
| raw_rows_read | rows read from data/raw/movies_raw.csv | 608 |
| exact_duplicate_rows | keep first occurrence, remove exact duplicates | 8 |
| invalid_rating | quarantine rows with rating outside 0-10 | 6 |
| inconsistent_genre_text | strip whitespace and Title-Case each genre | 60 |
| missing_director | fill missing director with 'Unknown' | 20 |
| invalid_runtime | set runtime <= 0 to missing | 5 |
| missing_budget_usd | keep as unknown (missing), exclude from profit/ROI | 40 |
| zero_budget_usd | treat 0 as unknown (missing), exclude from profit/ROI | 15 |
| missing_revenue_usd | keep as unknown (missing), exclude from profit/ROI | 10 |
| zero_revenue_usd | treat 0 as unknown (missing), exclude from profit/ROI | 35 |
| profit_unknown | profit/ROI left missing where budget or revenue unknown | 100 |
| clean_rows_written | rows written to data/clean/movies_clean.csv | 594 |

## Design
A star schema (`sql/schema.sql`, ER diagram in `docs/ER_Diagram.md`): `fact_movie` (budget, revenue, profit, ROI, rating, votes, bands) with `dim_movie`, `dim_year`, `dim_genre` and the many-to-many `bridge_movie_genre`. Primary/foreign keys and CHECK constraints enforce rating 0–10 and positive-or-unknown money. Oracle differences (NUMBER/VARCHAR2/DATE, FETCH FIRST instead of LIMIT) are documented in the SQL files. Committed files are UTF-8 text only, so the database, Power BI and Excel binaries are gitignored and regenerated from scripts/guides; charts are SVG.

## Implementation
Pipeline: `01_generate_data.py` → `02_clean_data.py` → `03_load_and_query.py` (builds SQLite DB and runs 8 SQL queries using JOIN, GROUP BY, CASE and a LAG window function) → `04_analysis.py` (KPIs + 4 SVG charts) → `tests/test_pipeline.py`. Presentation routes: Jupyter notebook, Streamlit app with genre/year/rating filters, Power BI model/report guides with DAX, Excel Power Query/pivot guide with pivot summaries. One Git commit per step,.

## Results
### Headline KPIs (`reports/kpis.json`)
| KPI | Value |
|---|---|
| Movies analysed | 594 (2000–2024) |
| Average / median rating | 6.83 / 6.9 |
| Total revenue (known) | USD 130,134,570,564 across 549 movies |
| Average revenue (known) | USD 237,039,290 |
| Total profit (known) | USD 89,334,802,878 across 494 movies |
| Average profit (known) | USD 180,839,681 |
| Median ROI | 1.7 |
| % profitable (known profit) | 87.7% |
| Top genre by avg rating | Drama (7.15, 99 movie-genre rows) |
| Top genre by total revenue | Animation (USD 35,432,354,303) |
| Top movie by profit | The Iron Monsoon (2012, Adventure, rating 6.3, profit USD 4,951,854,272) |

### Genre results (BQ1; movie counted once per genre)
| Genre | Movies | Avg rating | Avg revenue | Total revenue |
|---|---|---|---|---|
| Drama | 99 | 7.15 | USD 136,398,921 | USD 12,139,504,026 |
| Animation | 100 | 7.11 | USD 380,993,057 | USD 35,432,354,303 |
| Adventure | 84 | 7.03 | USD 338,470,700 | USD 26,062,243,958 |
| Thriller | 85 | 6.98 | USD 198,152,535 | USD 15,852,202,806 |
| Crime | 83 | 6.96 | USD 168,537,029 | USD 12,808,814,261 |
| Sci-Fi | 115 | 6.86 | USD 318,537,620 | USD 33,764,987,732 |
| Romance | 111 | 6.78 | USD 153,998,369 | USD 15,245,838,604 |
| Action | 82 | 6.74 | USD 242,203,322 | USD 18,891,859,151 |
| Comedy | 78 | 6.57 | USD 247,375,665 | USD 18,305,799,243 |
| Horror | 88 | 6.33 | USD 126,746,204 | USD 10,393,188,756 |

### Rating bands (BQ4, SQL Q4)
| rating_band | movies | avg_revenue_usd | avg_profit_usd | avg_roi |
|---|---|---|---|---|
| Poor | 38 | 86021607.0 | 52471418.0 | 2.213 |
| Average | 155 | 210771285.0 | 158595246.0 | 2.089 |
| Good | 261 | 246374014.0 | 188777089.0 | 3.213 |
| Excellent | 140 | 289835297.0 | 226660915.0 | 3.803 |

### Budget bands (BQ5, SQL Q5)
| budget_band | movies_with_budget | movies_with_profit | avg_profit_usd | avg_roi | loss_making_movies |
|---|---|---|---|---|---|
| Low | 126 | 111 | 39513081.0 | 3.326 | 13 |
| Medium | 239 | 222 | 105560982.0 | 2.634 | 30 |
| High | 174 | 161 | 382076477.0 | 3.245 | 18 |

Top-10-by-profit (BQ3) is in `reports/query_results/Q3_top10_profit.csv`, the README and chart `reports/charts/03_top10_profit.svg`; yearly trend (BQ2) is in `reports/query_results/Q2_year_trend.csv` and chart `reports/charts/01_yearly_trend.svg`.

## Insights and recommendations
- Quality and money leadership differ: Drama rates highest (7.15) while Animation earns the most in total (USD 35,432,354,303), so a balanced slate should not chase only one.
- Profitability is broad but not guaranteed: 87.7% of the 494 profit-known movies made money, with median ROI 1.7 — budget-band ROI and loss counts (Q5 table above) should be checked before favouring high budgets.
- The most profitable movie, The Iron Monsoon, has a rating of 6.3, below the top genre averages — rating alone is a weak green-light rule; combine rating band, budget band and genre.
- Recommendation: re-point the same pipeline at real licensed IMDb/TMDB data before any real investment decision, and add inflation adjustment and marketing-cost data, which this dataset does not contain.

## Testing
`tests/test_pipeline.py` prints PASS/FAIL per test and saves `reports/test_results.csv`: **17/17 tests PASS**. Coverage: no duplicate keys/bridge pairs, no missing required fields, valid rating/year/money/runtime ranges, profit definition, raw = clean + quarantine + duplicates reconciliation, bridge/dimension referential integrity, Python total equals SQL total, and manual recomputation (plain csv module) of average rating/revenue for Drama, Animation and Action matching SQL Q1. Key test cases from the project list — missing budget, multiple genres per movie, zero revenue — are handled explicitly in the cleaning step and checked here.

## Limitations
The dataset is synthetic with invented titles/directors, so no finding describes the real film industry. Money is not inflation-adjusted and excludes marketing/distribution costs. Profit is unknown for movies with missing/zero budget or revenue, so profit KPIs cover only the 494 movies where both are known. Power BI (.pbix) and Excel (.xlsx) deliverables are guides plus CSV summaries, not committed binaries, because committed files must be UTF-8 text; Streamlit is code-only here and must be installed to run.

## Conclusion
The project delivers a verified, reproducible answer to its five business questions on the synthetic dataset: genre rating/revenue rankings, yearly trends, a top-10-by-profit list, rating-band and budget-band profitability, all reconciled between Python and SQL and covered by passing tests. The same step-by-step structure, schema and queries can be reused on real IMDb/TMDB data.

## References
- ABES 2nd Year B.Tech Data Analyst Project List, Project 22: Movie Ratings and Box-Office Analysis (project brief supplied by the student).
- IMDb non-commercial datasets and TMDB API documentation — real-data alternatives for a future version, subject to their licences/terms (not used here; data is synthetic).
- pandas, matplotlib, SQLite, Power BI DAX and Streamlit official documentation.

## Deliverables and where to find them

- Multi-page Streamlit dashboard: `app/streamlit_app.py` (10 pages,
  shared genre/year/rating filters).
- Charts and diagrams: `assets/charts/` (6 PNG charts),
  `assets/diagrams/` (star-schema PNG, Mermaid and draw.io sources).
- Data layer: `data/raw`, `data/clean`, `data/processed`,
  `data/rejected`, `data/reports`, `database/movie_analytics.db`,
  `submission_data/`.
- SQL: `sql/schema.sql`, `sql/queries.sql`, `sql/views/`, and the Oracle
  package in `sql/oracle/`.
- Power BI package: `powerbi/` (datasets, DAX measures, theme, guides).
- Excel: `excel/movie_analysis_dashboard.xlsx`,
  `docs/data_dictionary.xlsx`.
- Reports: this report, `reports/Movie_Ratings_Box_Office_Report.pdf`,
  `reports/Dataset_Details_Report.pdf`, `reports/kpis.json`,
  `reports/reconciliation_report.csv`, `reports/test_results.csv`.
- One command rebuilds everything: `python3 src/run_pipeline.py`.
