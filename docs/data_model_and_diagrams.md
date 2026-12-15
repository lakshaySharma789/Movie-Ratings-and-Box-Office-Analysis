# Data Model and Diagrams

Star schema with one fact table, three dimensions and a many-to-many
genre bridge. Diagram files live in `assets/diagrams/`
(`star_schema_diagram.png`, `er_diagram.mmd`, `star_schema.mmd`,
`star_schema.drawio`); DDL is in `sql/schema.sql` (SQLite) and
`sql/oracle/01_oracle_ddl.sql` (Oracle).

![Star schema diagram](../assets/diagrams/star_schema_diagram.png)

| Table | Grain | Key columns | Rows |
|---|---|---|---:|
| `fact_movie` | one row per movie | `movie_id` PK/FK, `release_year` FK, budget, revenue, profit, ROI, rating, votes, bands | 594 |
| `dim_movie` | one row per movie | `movie_id` PK, title, release date, director, country, language, primary genre | 594 |
| `dim_year` | one row per release year | `release_year` PK, decade | 25 |
| `dim_genre` | one row per genre | `genre` PK | 10 |
| `bridge_movie_genre` | one row per movie–genre pair | `movie_id` + `genre` PK | 925 |

## Design decisions

- **Bridge table for genres.** 304 movies have more than one genre
  (average 1.56). Storing genres only as a pipe-separated string would
  make genre aggregates wrong or fragile; the bridge makes the rule
  explicit: count once at movie level, once per genre at genre level.
- **Bands stored on the fact.** `rating_band` (Poor/Average/Good/
  Excellent) and `budget_band` (Low/Medium/High) are derived during
  cleaning and stored, so SQL, Power BI, Excel and Streamlit all use
  identical band definitions. The queries also show the equivalent
  `CASE` expressions.
- **Unknown money as NULL.** Zero budget/revenue becomes NULL in the
  fact table, so `SUM`/`AVG`/`COUNT(column)` in SQL and DAX exclude
  unknown money automatically and denominators are always visible.
- **Year dimension, not date.** Analysis is at release-year grain, so
  `dim_year` (with decade) is the time dimension; `release_date` stays
  on `dim_movie` for display.
- **Constraints enforce the rules.** CHECK constraints keep rating in
  0–10, money positive-or-NULL, and bands within their value lists;
  foreign keys keep every fact/bridge row matched to its dimensions
  (verified by tests: 0 orphans).
