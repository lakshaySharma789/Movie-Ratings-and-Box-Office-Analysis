# Oracle SQL package

The course database is Oracle; locally the same star schema runs on SQLite
(`sql/schema.sql`, `database/movie_analytics.db`). This folder holds the
Oracle equivalents so the project can be demonstrated on either engine.

| File | Purpose |
|---|---|
| `01_oracle_ddl.sql` | Create dim/fact/bridge tables with Oracle types (`NUMBER`, `VARCHAR2`, `DATE`), PK/FK/CHECK constraints and indexes |
| `02_oracle_load.ctl` | SQL*Loader control file for `data/clean/movies_clean.csv` into a staging table |
| `03_oracle_views.sql` | Analytical views (full movie view, genre performance, yearly trend, profit ranking) |
| `04_oracle_queries.sql` | The 8 analytical queries in Oracle syntax |

## Load sequence

1. Run `01_oracle_ddl.sql` in SQL Developer / SQL*Plus.
2. Create the `stg_movies` staging table (DDL is in the header of
   `02_oracle_load.ctl`), then load the cleaned CSV:

   ```text
   sqlldr userid=<user>/<password> control=02_oracle_load.ctl data=../../data/clean/movies_clean.csv
   ```

3. Populate the star schema from staging (dimensions first, then fact,
   then the genre bridge by splitting the pipe-separated `genres` list):

   ```sql
   INSERT INTO dim_movie
     SELECT movie_id, title, release_date, director, country, language,
            primary_genre FROM stg_movies;
   INSERT INTO dim_year
     SELECT DISTINCT release_year, TRUNC(release_year, -1) FROM stg_movies;
   INSERT INTO fact_movie
     SELECT movie_id, release_year, runtime_min, budget_usd, revenue_usd,
            profit_usd, roi, rating, votes, rating_band, budget_band
     FROM stg_movies;
   -- dim_genre / bridge_movie_genre: load data/clean/movie_genres.csv the
   -- same way, or split stg_movies.genres with REGEXP_SUBSTR + CONNECT BY.
   COMMIT;
   ```

4. Run `03_oracle_views.sql`, then `04_oracle_queries.sql`. Results match
   `reports/query_results/*.csv` from the SQLite run (see
   `reports/reconciliation_report.csv`).

## SQLite vs Oracle differences used here

- Types: `INTEGER/REAL/TEXT` → `NUMBER/VARCHAR2`, release date text → `DATE`
  with `TO_DATE(value, 'YYYY-MM-DD')` when inserting from text.
- Top-n: `LIMIT 10` → `FETCH FIRST 10 ROWS ONLY`.
- Rebuild: `DROP TABLE IF EXISTS` → PL/SQL loop over `user_tables` with
  `CASCADE CONSTRAINTS`.
- `ROUND`, `AVG`, `SUM`, `COUNT`, `CASE`, `LAG`, `RANK` behave the same.
