# ER Diagram and Data Model

## Star schema
- **fact_movie** — one row per movie; measures: budget, revenue, profit, ROI, rating, votes, runtime; bands for rating/budget.
- **dim_movie** — title, release date, director, country, language, primary genre.
- **dim_year** — release year and decade (the date dimension; in Power BI this becomes the marked date/year table).
- **dim_genre** — one row per genre.
- **bridge_movie_genre** — many-to-many bridge between movies and genres (multi-genre handling: count once at movie level, once per genre at genre level).

```mermaid
erDiagram
    dim_movie ||--|| fact_movie : "has measures"
    dim_year ||--o{ fact_movie : "released in"
    dim_movie ||--o{ bridge_movie_genre : "has genres"
    dim_genre ||--o{ bridge_movie_genre : "labels"
    dim_movie {
        int movie_id PK
        text title
        date release_date
        text director
        text country
        text language
        text primary_genre
    }
    dim_year {
        int release_year PK
        int decade
    }
    dim_genre {
        text genre PK
    }
    fact_movie {
        int movie_id PK_FK
        int release_year FK
        int budget_usd
        int revenue_usd
        int profit_usd
        float roi
        float rating
        int votes
    }
    bridge_movie_genre {
        int movie_id PK_FK
        text genre PK_FK
    }
```

## Drawing it in draw.io
1. Insert five table shapes (Arrange → Insert → Table) named as above, or use the Mermaid import (Extras → Edit Diagram) and paste the `erDiagram` block.
2. Put `fact_movie` in the centre, `dim_movie`/`dim_year` on the left/right, and `bridge_movie_genre` + `dim_genre` below.
3. Connect with crow's-foot ends: one dim row to many fact/bridge rows; label the bridge lines "1 movie : many genres" and "1 genre : many movies".
4. Bold primary keys, mark foreign keys with "FK", and add a note: "NULL budget/revenue = unknown, excluded from profit/ROI".

## Oracle changes (summary)
`NUMBER`/`VARCHAR2(n)`/`DATE` types, `TO_DATE` for date literals, identity columns or sequences for generated keys, `CASCADE CONSTRAINTS` on drops. Constraints and join logic are unchanged. See comments in `sql/schema.sql`.
