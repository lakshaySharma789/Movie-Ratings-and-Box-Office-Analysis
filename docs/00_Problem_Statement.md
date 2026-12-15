# Movie Ratings and Box-Office Analysis: Problem Statement

**Student context:** B.Tech 2nd-year Data Analytics project (ABES Project 22, Sports and Entertainment domain).
**Tools:** Python (pandas, matplotlib), Oracle SQL in the course / SQLite locally, Power BI, and Excel.

## Problem statement (3 sentences)
Film-makers, studios and streaming platforms must decide which kinds of movies to fund, yet audience ratings, budgets and box-office revenue are scattered across sources and often incomplete or inconsistent. This project builds a clean, reproducible dataset modelled on IMDb/TMDB-style fields and analyses how genre, release year, budget and rating relate to revenue and profit. The result is a set of verified KPIs, SQL queries, charts and dashboard guides that show which movie profiles earn the most and where money is lost.

> **Data honesty note:** The dataset used here is clearly labelled **synthetic** data modelled on TMDB/IMDb fields, with invented titles and directors. It is not real IMDb or TMDB data, so findings demonstrate method, not real-world box-office facts.

## Measurable objectives
1. Generate and clean a reproducible dataset of about 600 movies (2000–2024) with a fixed seed, documenting every data-quality issue and the rows affected by each cleaning rule in `reports/data_quality_log.csv`.
2. Compute genre-level average rating and revenue correctly, verifying the averages for 3 genres by an independent recomputation in the test suite.
3. Identify the top 10 movies by profit (revenue − budget, only where both are known and > 0) and report total/average revenue and profit with the count of movies they are based on.
4. Answer all 5 business questions below using Python, at least 7 SQL queries (JOIN, GROUP BY, CASE, window function), 4 charts, and Power BI / Excel / Streamlit dashboard routes, with Python and SQL totals reconciled in tests.

## Business questions
- **BQ1:** Which genres have the highest average rating and the highest average/total revenue?
- **BQ2:** How have movie counts, average rating, revenue and profit changed by release year?
- **BQ3:** Which 10 movies made the most profit, and what genres/years/ratings do they share?
- **BQ4:** Do higher-rated movies earn more? Compare revenue, profit and ROI across rating bands.
- **BQ5:** How does profitability (profit, ROI, share of loss-making movies) vary by budget band?

## KPI definitions
| KPI | Definition | Notes |
|---|---|---|
| Movies analysed | Count of distinct `movie_id` in cleaned data | A multi-genre movie counts **once** here |
| Average rating | Mean of `rating` (0–10 scale) over cleaned movies | Invalid ratings (>10 or <0) are quarantined, not averaged |
| Total / average revenue | Sum / mean of `revenue_usd` where revenue is known (> 0) | Zero revenue is treated as unknown, row retained |
| Total profit | Sum of `revenue_usd − budget_usd` where both are known (> 0) | Count of movies included is always reported alongside |
| ROI | `(revenue − budget) / budget` where both are known (> 0) | Median ROI reported to reduce outlier effect |
| % profitable | Share of profit-known movies with profit > 0 | Denominator = movies with known profit only |
| Genre averages | Mean rating/revenue per genre | A multi-genre movie counts **once per genre** in genre-level analysis only |
| Top genre / top movie | Genre with highest average rating (minimum 20 movies); movie with highest profit | Minimum-count rule avoids one-movie genres winning |

## Key handling rules (used everywhere)
- **Missing/zero budget or revenue** = unknown money, not zero money: the movie stays in rating/genre counts but is excluded from profit/ROI.
- **Multiple genres:** pipe-separated in raw data (e.g. `Action|Drama`), exploded into a bridge table; counted once at movie level, once per genre at genre level.
- **Invalid rows** (e.g. rating > 10) are quarantined to a separate file with a reason, never silently dropped.
