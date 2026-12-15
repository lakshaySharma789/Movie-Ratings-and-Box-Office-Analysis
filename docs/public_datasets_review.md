# Public Datasets Review

Why this project uses a clearly labelled synthetic dataset instead of a
downloaded one, and what would change with real data.

| Source | What it offers | Limitation for this project |
|---|---|---|
| IMDb non-commercial datasets | Titles, years, genres, ratings, votes for millions of movies | No budget or box-office revenue, so profit/ROI questions cannot be answered; non-commercial licence terms apply |
| TMDB API / exports | Metadata, genres, popularity, some budget/revenue fields | Requires an API key/account; budget/revenue coverage is patchy and often zero, which still needs the unknown-money handling built here |
| Kaggle TMDB/IMDb movie datasets | Ready-made CSVs with budget, revenue, rating, genres | Requires a Kaggle account to download; licence and provenance vary by uploader; values are a snapshot of unknown freshness |
| The Numbers / Box Office Mojo | Box-office revenue by title | No bulk free download; scraping would breach site terms and is out of scope |

## Decision

Generate a synthetic dataset modelled on TMDB/IMDb-style fields
(`src/01_generate_data.py`, fixed seed 42, invented titles and
directors), with the same quality problems real movie data has:
missing/zero budget and revenue, duplicate rows, inconsistent genre
text, invalid ratings, multi-genre movies. This keeps the project
fully reproducible by anyone who clones the repo — no account, API key
or licence question — while every cleaning rule, query, KPI and
dashboard is exactly what real data would need.

## Swapping in real data later

1. Download a Kaggle TMDB-style CSV (or build one from the TMDB API)
   under its licence, and save it as `data/raw/movies_raw.csv` with the
   same columns (see `docs/Data_Dictionary.md`).
2. Re-run `python3 src/run_pipeline.py`. Cleaning rules, star schema,
   SQL, KPIs, charts, Excel/Power BI exports and tests are unchanged.
3. Update the data-source labels in the README and report, and re-check
   the acceptance criteria (genre averages, top 10 by profit) on the
   new numbers.
