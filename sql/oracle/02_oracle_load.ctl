-- SQL*Loader control file: load the cleaned CSV into a staging table,
-- then populate the star schema with INSERT ... SELECT (see README_oracle.md).
-- Usage: sqlldr userid=<user>/<password> control=02_oracle_load.ctl
--        data=../../data/clean/movies_clean.csv
-- First create the staging table:
--   CREATE TABLE stg_movies (
--     movie_id NUMBER, title VARCHAR2(200), release_date DATE,
--     release_year NUMBER, genres VARCHAR2(200), director VARCHAR2(120),
--     country VARCHAR2(60), language VARCHAR2(60), runtime_min NUMBER,
--     budget_usd NUMBER, revenue_usd NUMBER, rating NUMBER, votes NUMBER,
--     primary_genre VARCHAR2(40), genre_count NUMBER, profit_usd NUMBER,
--     roi NUMBER, rating_band VARCHAR2(12), budget_band VARCHAR2(12));
LOAD DATA
CHARACTERSET UTF8
INFILE 'movies_clean.csv'
BADFILE 'movies_clean.bad'
DISCARDFILE 'movies_clean.dsc'
APPEND
INTO TABLE stg_movies
FIELDS TERMINATED BY ',' OPTIONALLY ENCLOSED BY '"'
TRAILING NULLCOLS
(
    movie_id,
    title,
    release_date DATE "YYYY-MM-DD",
    release_year,
    genres,
    director,
    country,
    language,
    runtime_min,
    budget_usd,
    revenue_usd,
    rating,
    votes,
    primary_genre,
    genre_count,
    profit_usd,
    roi,
    rating_band,
    budget_band
)
