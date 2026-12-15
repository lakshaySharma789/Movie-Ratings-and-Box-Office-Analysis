-- SQL queries answering BQ1-BQ5 (SQLite; Oracle differences noted).
-- Oracle: ROUND/AVG/SUM/COUNT/CASE/LAG work the same; use FETCH FIRST 10
-- ROWS ONLY instead of LIMIT 10; string concatenation is || in both.

-- Q1_genre_rating_revenue: BQ1 genre average rating and revenue (bridge join; movie counted once per genre)
SELECT g.genre,
       COUNT(*) AS movie_genre_rows,
       ROUND(AVG(f.rating), 2) AS avg_rating,
       COUNT(f.revenue_usd) AS movies_with_revenue,
       ROUND(AVG(f.revenue_usd), 0) AS avg_revenue_usd,
       SUM(f.revenue_usd) AS total_revenue_usd
FROM bridge_movie_genre g
JOIN fact_movie f ON f.movie_id = g.movie_id
GROUP BY g.genre
ORDER BY avg_rating DESC;

-- Q2_year_trend: BQ2 yearly trend with LAG window function for revenue change
SELECT release_year,
       COUNT(*) AS movies,
       ROUND(AVG(rating), 2) AS avg_rating,
       SUM(revenue_usd) AS total_revenue_usd,
       SUM(profit_usd) AS total_profit_usd,
       SUM(revenue_usd) - LAG(SUM(revenue_usd)) OVER (ORDER BY release_year)
           AS revenue_change_vs_prev_year
FROM fact_movie
GROUP BY release_year
ORDER BY release_year;

-- Q3_top10_profit: BQ3 top 10 movies by profit
SELECT m.title, f.release_year, m.primary_genre, f.rating,
       f.budget_usd, f.revenue_usd, f.profit_usd, ROUND(f.roi, 2) AS roi
FROM fact_movie f
JOIN dim_movie m ON m.movie_id = f.movie_id
WHERE f.profit_usd IS NOT NULL
ORDER BY f.profit_usd DESC
LIMIT 10;

-- Q4_rating_bands: BQ4 revenue/profit/ROI by rating band (CASE expression)
SELECT CASE WHEN rating < 5.5 THEN 'Poor'
            WHEN rating < 6.5 THEN 'Average'
            WHEN rating < 7.5 THEN 'Good'
            ELSE 'Excellent' END AS rating_band,
       COUNT(*) AS movies,
       ROUND(AVG(revenue_usd), 0) AS avg_revenue_usd,
       ROUND(AVG(profit_usd), 0) AS avg_profit_usd,
       ROUND(AVG(roi), 3) AS avg_roi
FROM fact_movie
GROUP BY rating_band
ORDER BY MIN(rating);

-- Q5_budget_bands: BQ5 profitability by budget band (CASE + conditional aggregation)
SELECT CASE WHEN budget_usd < 20000000 THEN 'Low'
            WHEN budget_usd < 60000000 THEN 'Medium'
            ELSE 'High' END AS budget_band,
       COUNT(*) AS movies_with_budget,
       COUNT(profit_usd) AS movies_with_profit,
       ROUND(AVG(profit_usd), 0) AS avg_profit_usd,
       ROUND(AVG(roi), 3) AS avg_roi,
       SUM(CASE WHEN profit_usd < 0 THEN 1 ELSE 0 END) AS loss_making_movies
FROM fact_movie
WHERE budget_usd IS NOT NULL
GROUP BY budget_band
ORDER BY MIN(budget_usd);

-- Q6_country_language: average rating/revenue by country and language
SELECT m.country, m.language,
       COUNT(*) AS movies,
       ROUND(AVG(f.rating), 2) AS avg_rating,
       ROUND(AVG(f.revenue_usd), 0) AS avg_revenue_usd
FROM fact_movie f
JOIN dim_movie m ON m.movie_id = f.movie_id
GROUP BY m.country, m.language
ORDER BY movies DESC;

-- Q7_genre_profitability: share of profitable movies per genre
SELECT g.genre,
       COUNT(f.profit_usd) AS movies_with_profit,
       SUM(CASE WHEN f.profit_usd > 0 THEN 1 ELSE 0 END) AS profitable_movies,
       ROUND(100.0 * SUM(CASE WHEN f.profit_usd > 0 THEN 1 ELSE 0 END)
             / COUNT(f.profit_usd), 1) AS pct_profitable,
       ROUND(AVG(f.profit_usd), 0) AS avg_profit_usd
FROM bridge_movie_genre g
JOIN fact_movie f ON f.movie_id = g.movie_id
GROUP BY g.genre
ORDER BY pct_profitable DESC;

-- Q8_overall_totals: headline totals for Python-vs-SQL reconciliation
SELECT COUNT(*) AS movies,
       ROUND(AVG(rating), 4) AS avg_rating,
       SUM(revenue_usd) AS total_revenue_usd,
       COUNT(revenue_usd) AS movies_with_revenue,
       SUM(profit_usd) AS total_profit_usd,
       COUNT(profit_usd) AS movies_with_profit
FROM fact_movie;
