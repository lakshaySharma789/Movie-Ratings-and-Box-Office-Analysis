# Data Dictionary

Raw sample (first rows of `data/raw/movies_raw.csv`) has headers: `movie_id, title, release_date, release_year, genres, director, country, language, runtime_min, budget_usd, revenue_usd, rating, votes`.

The same dictionary is in `docs/data_dictionary.csv` for pasting into Excel (a.xlsx is not committed because committed files must be UTF-8 text).

| Table | Column | Type | Description | Example |
|---|---|---|---|---|
| movies_raw | movie_id | INTEGER | Unique movie identifier (duplicates injected in raw) | 1 |
| movies_raw | title | TEXT | Invented movie title | The Midnight Harbour |
| movies_raw | release_date | DATE (YYYY-MM-DD) | Release date | 2007-01-25 |
| movies_raw | release_year | INTEGER | Release year 2000-2024 | 2007 |
| movies_raw | genres | TEXT | Pipe-separated genres; casing/whitespace may be inconsistent in raw | Comedy|Adventure |
| movies_raw | director | TEXT | Invented director name; may be missing in raw | Priya Costa |
| movies_raw | country | TEXT | Production country | India |
| movies_raw | language | TEXT | Primary language | Hindi |
| movies_raw | runtime_min | INTEGER | Runtime in minutes; zero/negative values injected in raw | 137 |
| movies_raw | budget_usd | INTEGER (USD) | Production budget; blank or 0 means unknown | 72617273 |
| movies_raw | revenue_usd | INTEGER (USD) | Box-office revenue; blank or 0 means unknown | 149377516 |
| movies_raw | rating | REAL (0-10) | Audience rating; values >10 injected as invalid | 7.8 |
| movies_raw | votes | INTEGER | Number of rating votes | 39178 |
| movies_clean | movie_id | INTEGER PK | Unique movie identifier, one row per movie | 1 |
| movies_clean | title | TEXT | Movie title, trimmed | The Midnight Harbour |
| movies_clean | release_date | DATE | Release date | 2007-01-25 |
| movies_clean | release_year | INTEGER | Release year | 2007 |
| movies_clean | genres | TEXT | Normalised pipe-separated genres (Title Case, no extra spaces) | Comedy|Adventure |
| movies_clean | primary_genre | TEXT | First listed genre | Comedy |
| movies_clean | genre_count | INTEGER | Number of genres for the movie | 2 |
| movies_clean | director | TEXT | Director, or 'Unknown' if missing in raw | Priya Costa |
| movies_clean | country | TEXT | Production country | India |
| movies_clean | language | TEXT | Primary language | Hindi |
| movies_clean | runtime_min | INTEGER / NULL | Runtime; NULL if raw value was <= 0 | 137 |
| movies_clean | budget_usd | INTEGER / NULL | Budget; NULL if missing or 0 in raw (unknown) | 72617273 |
| movies_clean | revenue_usd | INTEGER / NULL | Revenue; NULL if missing or 0 in raw (unknown) | 149377516 |
| movies_clean | rating | REAL (0-10) | Valid rating only; invalid rows quarantined | 7.8 |
| movies_clean | votes | INTEGER | Number of rating votes | 39178 |
| movies_clean | profit_usd | INTEGER / NULL | revenue - budget, only where both known (>0) | 76760343 |
| movies_clean | roi | REAL / NULL | profit / budget, only where both known (>0) | 1.057 |
| movies_clean | rating_band | TEXT | Poor (<5.5), Average (5.5-<6.5), Good (6.5-<7.5), Excellent (>=7.5) | Excellent |
| movies_clean | budget_band | TEXT / NULL | Low (<20M), Medium (20M-<60M), High (>=60M); NULL if budget unknown | High |
| movie_genres | movie_id | INTEGER FK | Movie identifier (bridge table) | 1 |
| movie_genres | genre | TEXT | One genre of the movie; one row per movie-genre pair | Comedy |
| quarantine | movie_id | INTEGER | Quarantined movie identifier | 42 |
| quarantine | quarantine_reason | TEXT | Why the row was excluded from clean data | rating outside 0-10 |

**Multi-genre rule:** `movies_clean` has one row per movie; `movie_genres` has one row per movie-genre pair. Movie-level KPIs count a movie once; genre-level analysis counts it once per genre.
