-- Star schema for Movie Ratings and Box-Office Analysis (SQLite).
-- Oracle differences: use NUMBER instead of INTEGER/REAL for measures,
-- VARCHAR2(n) instead of TEXT, DATE with TO_DATE(...) for release_date,
-- GENERATED ALWAYS AS IDENTITY (or a SEQUENCE) instead of plain INTEGER
-- keys, and DROP TABLE... CASCADE CONSTRAINTS when rebuilding.
-- CHECK / PRIMARY KEY / FOREIGN KEY syntax below works in both.

DROP TABLE IF EXISTS bridge_movie_genre;
DROP TABLE IF EXISTS fact_movie;
DROP TABLE IF EXISTS dim_genre;
DROP TABLE IF EXISTS dim_year;
DROP TABLE IF EXISTS dim_movie;

CREATE TABLE dim_movie (
    movie_id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    release_date TEXT, -- Oracle: DATE
    director TEXT NOT NULL DEFAULT 'Unknown',
    country TEXT,
    language TEXT,
    primary_genre TEXT
);

CREATE TABLE dim_year (
    release_year INTEGER PRIMARY KEY CHECK (release_year BETWEEN 1900 AND 2100),
    decade INTEGER NOT NULL
);

CREATE TABLE dim_genre (
    genre TEXT PRIMARY KEY
);

CREATE TABLE fact_movie (
    movie_id INTEGER PRIMARY KEY REFERENCES dim_movie(movie_id),
    release_year INTEGER NOT NULL REFERENCES dim_year(release_year),
    runtime_min INTEGER CHECK (runtime_min IS NULL OR runtime_min > 0),
    budget_usd INTEGER CHECK (budget_usd IS NULL OR budget_usd > 0),
    revenue_usd INTEGER CHECK (revenue_usd IS NULL OR revenue_usd > 0),
    profit_usd INTEGER, -- NULL where budget/revenue unknown
    roi REAL, -- Oracle: NUMBER(10,4)
    rating REAL NOT NULL CHECK (rating BETWEEN 0 AND 10),
    votes INTEGER CHECK (votes IS NULL OR votes >= 0),
    rating_band TEXT CHECK (rating_band IN ('Poor','Average','Good','Excellent')),
    budget_band TEXT CHECK (budget_band IN ('Low','Medium','High'))
);

-- Many-to-many bridge: one row per movie-genre pair.
-- Movie-level KPIs use fact_movie (count once); genre-level analysis
-- joins through this bridge (count once per genre).
CREATE TABLE bridge_movie_genre (
    movie_id INTEGER NOT NULL REFERENCES dim_movie(movie_id),
    genre TEXT NOT NULL REFERENCES dim_genre(genre),
    PRIMARY KEY (movie_id, genre)
);
