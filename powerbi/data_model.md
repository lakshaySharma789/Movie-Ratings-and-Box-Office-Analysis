# Power BI data model

Star schema exported by `src/export_powerbi_assets.py` into
`powerbi/datasets/` (regenerate any time from the cleaned data).

| Table | Rows | Grain / key |
|---|---:|---|
| `fact_movie_performance` | 594 | one row per movie, `movie_id` |
| `dim_movie` | 594 | one row per movie, `movie_id` |
| `dim_year` | 25 | one row per release year (2000–2024), `release_year` |
| `dim_genre` | 10 | one row per genre, `genre` |
| `bridge_movie_genre` | 925 | one row per movie–genre pair |
| `vw_movie_analytics_full` | 594 | flat movie-level view for quick visuals |

## Relationships (single direction, dimension → fact/bridge)

- `dim_movie[movie_id]` 1 → * `fact_movie_performance[movie_id]`
- `dim_year[release_year]` 1 → * `fact_movie_performance[release_year]`
- `dim_movie[movie_id]` 1 → * `bridge_movie_genre[movie_id]`
- `dim_genre[genre]` 1 → * `bridge_movie_genre[genre]`

Genre visuals must go through `bridge_movie_genre`: a multi-genre movie
counts once in movie-level measures and once per genre in genre-level
visuals. To make genre slicers filter the fact table, set the
`bridge_movie_genre` → `fact_movie_performance` path via `dim_movie`
(bidirectional filtering on the bridge relationships), or build genre
visuals from `vw_movie_analytics_full` plus the bridge.

## Column notes

- Money columns are USD, not inflation-adjusted. Blank budget/revenue
  means **unknown** (zero was converted to blank during cleaning), so
  `SUM`/`AVERAGE` in DAX automatically exclude unknown money and
  `COUNT(column)` gives the number of movies the total is based on.
- `profit_usd` and `roi` are blank unless budget and revenue are both
  known. `% profitable` must use movies-with-profit as denominator
  (see `dax_measures.dax`).
- Mark `dim_year` as the year table; there is no daily date dimension
  because analysis is at release-year grain.
