# Power BI Report Guide (3 pages)

Build this after the model in `docs/PowerBI_Model_Guide.md`. The `.pbix` is binary and is not committed; this guide is the committed deliverable.

## Page 1 — Overview
| Visual | Fields | Question |
|---|---|---|
| 4 KPI cards | Movies, Avg Rating, Total Revenue, Pct Profitable | Headline scale and quality |
| Column + line combo | Axis `dim_year[release_year]`, columns Total Revenue, line Avg Rating | BQ2 yearly trend |
| Bar chart | `rating_band` vs Avg Profit (measure: `AVERAGE(fact_movie[profit_usd])`) | BQ4 do higher ratings earn more? |
| Table | Top 10 by profit: title, year, primary_genre, rating, profit (Top N filter = 10 on profit) | BQ3 |

Slicers: `dim_year[release_year]` (range), `rating_band`.

## Page 2 — Genre
| Visual | Fields | Question |
|---|---|---|
| Bar chart | `dim_genre[genre]` vs Avg Rating, sorted descending | BQ1 best-rated genres |
| Bar chart | `dim_genre[genre]` vs Avg Revenue | BQ1 best-earning genres |
| Scatter | X Avg Rating, Y Avg Revenue, details genre, size Movies | Quality vs money trade-off |
| Table | genre, Movies, Avg Rating, Total Revenue, Pct Profitable | Genre scorecard (matches SQL Q1/Q7) |

Slicers: genre (multi-select), release year. Add a text box: "Multi-genre movies count once per genre on this page; totals exceed the movie count."

## Page 3 — Year / Profit
| Visual | Fields | Question |
|---|---|---|
| Line chart | release_year vs Total Profit and Total Revenue | Profit trend (BQ2) |
| Column chart | `budget_band` vs Avg ROI and Pct Profitable | BQ5 budget-band profitability |
| Bar chart | country/language vs Avg Rating | Where strong ratings come from (SQL Q6) |
| Table | Loss-making movies: title, year, budget, revenue, profit (filter profit < 0, sort ascending) | Problem area: biggest losses |

Slicers: budget_band, country, language.

## Drill-through
1. Create a hidden page **Movie Detail** with cards (title, director, year, rating, budget, revenue, profit, ROI) and a genre list from `bridge_movie_genre`.
2. On Movie Detail, drag `dim_movie[title]` into **Drill-through filters** (Visualizations pane).
3. On Page 1's Top-10 table, right-click a title → **Drill through → Movie Detail**. Add a Back button (Insert → Buttons → Back).

## Formatting tips for readable colours
- Use one accent colour for revenue (e.g. blue `#4C78A8`), one for profit (orange `#F58518`), one for rating (green `#54A24B`) — same palette as the Python SVG charts, so all routes look consistent.
- Never rely on colour alone: label values on bars, keep axis titles with units ("USD", "rating 0–10").
- Format money measures as currency with 0 decimals, or divide by 1e6 and label "million USD" to avoid unreadable axes.
- White/light background, dark text, minimum 10–11pt labels; check contrast before presenting.
- Sync slicers across pages (View → Sync slicers) for year and genre so pages stay consistent.
- Add a footer text box on every page: "Synthetic IMDb/TMDB-style data — method demonstration, not real box-office figures."
