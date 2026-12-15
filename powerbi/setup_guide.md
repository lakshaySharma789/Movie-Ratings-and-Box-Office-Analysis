# Power BI setup guide (click by click)

1. Open **Power BI Desktop** → **Get data → Text/CSV** → load every file
   in `powerbi/datasets/` (`dim_movie`, `dim_genre`, `dim_year`,
   `bridge_movie_genre`, `fact_movie_performance`,
   `vw_movie_analytics_full`). Click **Transform Data** first and set
   money/rating/votes columns to Decimal/Whole Number if Power BI
   guesses text, then **Close & Apply**.
2. Open **Model view** and create the four relationships listed in
   `powerbi/data_model.md` (drag key column onto matching key column).
   Keep cross-filter direction **Single** except the bridge path noted
   there.
3. Select `dim_year` → **Table tools → Mark as date table** is not
   applicable at year grain; instead sort `release_year` ascending and
   hide the key columns (`movie_id` in fact/bridge) from report view.
4. **Modelling → New measure**: paste each measure from
   `powerbi/dax_measures.dax` one at a time. Format money measures as
   Currency (USD, 0 decimals), `Pct Profitable` as Percentage (1 decimal),
   ratings/ROI as Decimal (2 decimals).
5. **View → Themes → Browse for themes** → choose `powerbi/theme.json`.
6. Build the three report pages (full layout in
   `docs/PowerBI_Report_Guide.md`):
   - **Overview:** KPI cards (Movies Analysed, Average Rating, Total
     Revenue USD, Pct Profitable), revenue-by-year line chart, genre and
     year slicers.
   - **Genre:** average-rating and total-revenue bar charts by genre
     (through the bridge), genre profitability table.
   - **Year & Profit:** yearly trend with Revenue Change vs Prev Year,
     top-10 movies by profit table, rating-band and budget-band charts.
7. Add a drill-through page on `dim_movie[title]` showing one movie's
   budget, revenue, profit, ROI, rating and votes.
8. Sanity-check the cards against `reports/kpis.json`: 594 movies,
   average rating 6.83, total revenue USD 130,134,570,564, total profit
   USD 89,334,802,878, 87.7% profitable. If a card disagrees, a
   relationship or a blank-money column type is wrong.
9. Save as `Movie_Ratings_Box_Office.pbix` locally. The `.pbix` is a
   binary working file; the committed, reproducible Power BI package is
   this folder (datasets + DAX + theme + guides).
