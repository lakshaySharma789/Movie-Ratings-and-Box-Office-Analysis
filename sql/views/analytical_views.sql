-- Analytical views over the star schema (SQLite; Oracle version in
-- sql/oracle/03_oracle_views.sql). Run after sql/schema.sql + data load.

DROP VIEW IF EXISTS vw_movie_analytics_full;
DROP VIEW IF EXISTS vw_genre_performance;
DROP VIEW IF EXISTS vw_yearly_trend;
DROP VIEW IF EXISTS vw_top_movies_by_profit;

-- One row per movie with dimension attributes (movie-level analysis).
CREATE VIEW vw_movie_analytics_full AS
SELECT f.movie_id, m.title, m.release_date, f.release_year, y.decade,
       m.director, m.country, m.language, m.primary_genre,
       f.runtime_min, f.budget_usd, f.revenue_usd, f.profit_usd, f.roi,
       f.rating, f.votes, f.rating_band, f.budget_band
FROM fact_movie f
JOIN dim_movie m ON m.movie_id = f.movie_id
JOIN dim_year y ON y.release_year = f.release_year;

-- Genre-level performance (movie counted once per genre via the bridge).
CREATE VIEW vw_genre_performance AS
SELECT g.genre,
       COUNT(*) AS movie_genre_rows,
       ROUND(AVG(f.rating), 2) AS avg_rating,
       COUNT(f.revenue_usd) AS movies_with_revenue,
       ROUND(AVG(f.revenue_usd), 0) AS avg_revenue_usd,
       SUM(f.revenue_usd) AS total_revenue_usd,
       COUNT(f.profit_usd) AS movies_with_profit,
       ROUND(100.0 * SUM(CASE WHEN f.profit_usd > 0 THEN 1 ELSE 0 END)
             / NULLIF(COUNT(f.profit_usd), 0), 1) AS pct_profitable
FROM bridge_movie_genre g
JOIN fact_movie f ON f.movie_id = g.movie_id
GROUP BY g.genre;

-- Yearly trend with previous-year revenue change (LAG window function).
CREATE VIEW vw_yearly_trend AS
SELECT release_year,
       COUNT(*) AS movies,
       ROUND(AVG(rating), 2) AS avg_rating,
       SUM(revenue_usd) AS total_revenue_usd,
       SUM(profit_usd) AS total_profit_usd,
       SUM(revenue_usd) - LAG(SUM(revenue_usd)) OVER (ORDER BY release_year)
           AS revenue_change_vs_prev_year
FROM fact_movie
GROUP BY release_year;

-- Profit ranking; filter rank_no <= 10 for the top 10.
CREATE VIEW vw_top_movies_by_profit AS
SELECT RANK() OVER (ORDER BY f.profit_usd DESC) AS rank_no,
       m.title, f.release_year, m.primary_genre, f.rating,
       f.budget_usd, f.revenue_usd, f.profit_usd, ROUND(f.roi, 2) AS roi
FROM fact_movie f
JOIN dim_movie m ON m.movie_id = f.movie_id
WHERE f.profit_usd IS NOT NULL;
