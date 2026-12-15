# Power BI Model Guide

> A `.pbix` file is binary, so it is **not committed to Git** (committed files must be UTF-8 text). Build it locally in Power BI Desktop by following these steps, then save `MovieBoxOffice.pbix` outside the repo or accept that Git will ignore it (`.gitignore` already covers `*.pbix`).

## 1. Load the cleaned CSVs (click-by-click)
1. Open **Power BI Desktop** → **Home → Get data → Text/CSV**.
2. Select `data/clean/movies_clean.csv` → **Load** (or Transform Data to check types first).
3. Repeat for `data/clean/movie_genres.csv`.
4. In **Transform Data (Power Query)**: set `movie_id`, `release_year`, `votes` to Whole Number; `rating`, `roi` to Decimal Number; `budget_usd`, `revenue_usd`, `profit_usd` to Whole Number; `release_date` to Date. Blank budget/revenue/profit must stay blank (unknown), **not** 0.
5. Rename the tables to `fact_movie` (from movies_clean) and `bridge_movie_genre` (from movie_genres) in the Queries pane (right-click → Rename).

## 2. Build dimension tables
1. **Home → Enter data** is not needed; instead duplicate queries: right-click `fact_movie` query → **Reference**, keep only `movie_id, title, director, country, language, primary_genre`, remove duplicates → rename `dim_movie`.
2. Reference `fact_movie` again, keep only `release_year`, remove duplicates, add a custom column `decade = Number.IntegerDivide([release_year],10)*10` → rename `dim_year`.
3. Reference `bridge_movie_genre`, keep only `genre`, remove duplicates → rename `dim_genre`.
4. In `fact_movie`, keep measures/keys: `movie_id, release_year, runtime_min, budget_usd, revenue_usd, profit_usd, roi, rating, votes, rating_band, budget_band`.
5. **Close & Apply.**

## 3. Star-schema relationships (Model view)
1. Click **Model** view (left rail). Drag to create:
   - `dim_movie[movie_id]` → `fact_movie[movie_id]` (one-to-one / one-to-many, single direction dim → fact).
   - `dim_year[release_year]` → `fact_movie[release_year]` (one-to-many).
   - `dim_movie[movie_id]` → `bridge_movie_genre[movie_id]` (one-to-many).
   - `dim_genre[genre]` → `bridge_movie_genre[genre]` (one-to-many).
2. For genre filtering of fact measures, set the `bridge_movie_genre → fact_movie` path via `dim_movie`, or enable **bi-directional** cross-filter on `dim_movie ↔ bridge_movie_genre` only. Document the choice: genre visuals count a multi-genre movie once per genre; movie-level cards must use `fact_movie` without a genre slicer, or `DISTINCTCOUNT` (below).
3. Hide key columns (`movie_id` in fact/bridge) from Report view to keep the field list clean.

## 4. Mark the date/year table
1. If you add a full calendar table (Modeling → New table: `Calendar = CALENDAR(DATE(2000,1,1), DATE(2024,12,31))`), select it → **Table tools → Mark as date table** → choose the date column.
2. With only yearly data, mark `dim_year` as the year dimension instead and relate `dim_year[release_year]` to `fact_movie[release_year]`; do not mark a non-date table as a date table.

## 5. DAX measures (Modeling → New measure, one per block)
```DAX
Movies = DISTINCTCOUNT(fact_movie[movie_id])
```
Counts each movie once, even under a genre slicer.
```DAX
Avg Rating = AVERAGE(fact_movie[rating])
```
Mean audience rating (0–10) over filtered movies.
```DAX
Total Revenue = SUM(fact_movie[revenue_usd])
```
Known revenue only — blanks (unknown) are ignored, not treated as zero-profit.
```DAX
Avg Revenue = AVERAGE(fact_movie[revenue_usd])
```
Average revenue per movie with known revenue.
```DAX
Total Profit = SUM(fact_movie[profit_usd])
```
Profit where both budget and revenue are known.
```DAX
Movies With Profit = COUNT(fact_movie[profit_usd])
```
Denominator for profitability — always show it next to Total Profit.
```DAX
Pct Profitable =
DIVIDE(CALCULATE(COUNTROWS(fact_movie), fact_movie[profit_usd] > 0),
       [Movies With Profit])
```
Share of profit-known movies that made money (format as %).
```DAX
Median ROI = MEDIAN(fact_movie[roi])
```
Typical return on budget, robust to blockbuster outliers.
```DAX
Top Movie Profit = MAX(fact_movie[profit_usd])
```
Largest single-movie profit in the current filter context.
```DAX
Revenue Prev Year =
CALCULATE([Total Revenue], DATEADD(dim_year[release_year], -1, YEAR))
```
Prior-year revenue for trend comparison (use a real date table if DATEADD complains about a year-only column; otherwise use `LOOKUPVALUE` on `release_year - 1`).

## 6. Check the model
- Card `Movies` with no slicers must equal the cleaned movie count in `reports/kpis.json` (`movies_analysed`).
- `Total Revenue` / `Total Profit` cards must match `reports/kpis.json` and SQL Q8 (`reports/query_results/Q8_overall_totals.csv`).
- A genre table (genre, Movies, Avg Rating) will sum to more than the movie count — expected, because multi-genre movies count once per genre.
