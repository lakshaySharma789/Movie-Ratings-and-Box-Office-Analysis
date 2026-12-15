-- Oracle DDL for the movie star schema.
-- Same model as sql/schema.sql (SQLite), with Oracle types:
-- NUMBER for measures/keys, VARCHAR2 for text, DATE for release_date.

BEGIN
    FOR t IN (SELECT table_name FROM user_tables
              WHERE table_name IN ('BRIDGE_MOVIE_GENRE', 'FACT_MOVIE',
                                   'DIM_GENRE', 'DIM_YEAR', 'DIM_MOVIE')) LOOP
        EXECUTE IMMEDIATE 'DROP TABLE ' || t.table_name || ' CASCADE CONSTRAINTS';
    END LOOP;
END;
/

CREATE TABLE dim_movie (
    movie_id      NUMBER(10)    PRIMARY KEY,
    title         VARCHAR2(200) NOT NULL,
    release_date  DATE,
    director      VARCHAR2(120) DEFAULT 'Unknown' NOT NULL,
    country       VARCHAR2(60),
    language      VARCHAR2(60),
    primary_genre VARCHAR2(40)
);

CREATE TABLE dim_year (
    release_year NUMBER(4) PRIMARY KEY
                 CHECK (release_year BETWEEN 1900 AND 2100),
    decade       NUMBER(4) NOT NULL
);

CREATE TABLE dim_genre (
    genre VARCHAR2(40) PRIMARY KEY
);

CREATE TABLE fact_movie (
    movie_id     NUMBER(10) PRIMARY KEY
                 REFERENCES dim_movie (movie_id),
    release_year NUMBER(4) NOT NULL
                 REFERENCES dim_year (release_year),
    runtime_min  NUMBER(5)  CHECK (runtime_min IS NULL OR runtime_min > 0),
    budget_usd   NUMBER(15) CHECK (budget_usd IS NULL OR budget_usd > 0),
    revenue_usd  NUMBER(15) CHECK (revenue_usd IS NULL OR revenue_usd > 0),
    profit_usd   NUMBER(15),
    roi          NUMBER(10,4),
    rating       NUMBER(3,1) NOT NULL CHECK (rating BETWEEN 0 AND 10),
    votes        NUMBER(12) CHECK (votes IS NULL OR votes >= 0),
    rating_band  VARCHAR2(12)
                 CHECK (rating_band IN ('Poor','Average','Good','Excellent')),
    budget_band  VARCHAR2(12)
                 CHECK (budget_band IN ('Low','Medium','High'))
);

-- Many-to-many bridge: one row per movie-genre pair. Movie-level KPIs use
-- fact_movie (count once); genre-level analysis joins through this bridge
-- (count once per genre).
CREATE TABLE bridge_movie_genre (
    movie_id NUMBER(10)   NOT NULL REFERENCES dim_movie (movie_id),
    genre    VARCHAR2(40) NOT NULL REFERENCES dim_genre (genre),
    PRIMARY KEY (movie_id, genre)
);

CREATE INDEX idx_fact_year    ON fact_movie (release_year);
CREATE INDEX idx_bridge_genre ON bridge_movie_genre (genre);
