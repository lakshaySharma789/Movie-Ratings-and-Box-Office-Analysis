# Excel Route Guide

An `.xlsx` workbook is binary, so it is **not committed to Git**. Build it locally from the CSVs using these steps; the committed pivot-style summaries in `reports/excel_pivots/` are the checkable outputs. Save the workbook as `MovieBoxOffice.xlsx` locally (Git ignores `*.xlsx`).

## 1. Clean with Power Query (from raw)
1. **Data → Get Data → From File → From Text/CSV** → `data/raw/movies_raw.csv` → **Transform Data**.
2. **Remove duplicates:** select all columns → **Home → Remove Rows → Remove Duplicates** (removes the 8 exact duplicates).
3. **Fix text:** select `genres` → **Transform → Format → Trim**, then split by delimiter `|` only if you want separate genre columns; normalise casing with **Format → Capitalize Each Word** per part. Simpler and recommended: load `data/clean/movies_clean.csv` and `data/clean/movie_genres.csv` instead and use Power Query only to verify types.
4. **Replace errors / unknowns:** select `budget_usd`/`revenue_usd` → **Replace Values** 0 → blank (unknown money). Filter `rating` to 0–10 to see the invalid rows that the cleaning step quarantines — do not delete them silently; note the count.
5. Set types: IDs/year/votes Whole Number, rating/roi Decimal, money Whole Number, release_date Date. **Close & Load** to tables named `movies_clean` and `movie_genres`.

## 2. Pivot tables (Insert → PivotTable, from the loaded tables)
| Pivot | Rows | Values | Answers |
|---|---|---|---|
| Genre | genre (from movie_genres joined via Power Pivot / or use `reports/excel_pivots/pivot_genre.csv`) | Count of movie_id, Average of rating, Average/Sum of revenue_usd | BQ1 |
| Year | release_year | Count, Average rating, Sum revenue, Sum profit | BQ2 |
| Rating band | rating_band | Count, Average revenue/profit/roi | BQ4 |
| Budget band | budget_band | Count, Average profit/roi | BQ5 |
| Top 10 | title (Top 10 filter on Sum of profit_usd) | Sum of profit_usd | BQ3 |

For the genre pivot inside Excel, add both tables to the **Data Model** (Power Pivot) and relate `movie_genres[movie_id]` → `movies_clean[movie_id]`; remember multi-genre movies count once per genre there. The CSVs in `reports/excel_pivots/` show the expected result of each pivot.

## 3. Dashboard sheet with slicers
1. New sheet **Dashboard**: copy/link the 4 KPI cells (movies, avg rating, total revenue, % profitable), insert charts from the Year and Genre pivots (column + bar), and the Top-10 table.
2. **PivotTable Analyze → Insert Slicer** for `release_year`, `rating_band`, `budget_band`; right-click slicer → **Report Connections** to connect it to every pivot.
3. Title the sheet, add units to every number, and add the footer: "Synthetic IMDb/TMDB-style data — not real box-office figures."

## 4. Cross-check formulas (must match kpis.json / SQL Q8)
```excel
=COUNTA(movies_clean[movie_id]) -> movies_analysed
=AVERAGE(movies_clean[rating]) -> avg_rating
=SUM(movies_clean[revenue_usd]) -> total_revenue_usd
=COUNT(movies_clean[revenue_usd]) -> movies_with_revenue
=SUM(movies_clean[profit_usd]) -> total_profit_usd
=COUNT(movies_clean[profit_usd]) -> movies_with_profit
=COUNTIF(movies_clean[profit_usd],">0")/COUNT(movies_clean[profit_usd]) -> pct_profitable (as %)
=MEDIAN(movies_clean[roi]) -> median_roi
=MAX(movies_clean[profit_usd]) -> top movie profit
```
If any formula disagrees with `reports/kpis.json`, check for 0s left in budget/revenue (they must be blank) and for duplicate movie_ids.
