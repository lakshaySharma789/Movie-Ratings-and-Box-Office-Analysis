"""Clean data/raw/movies_raw.csv -> data/clean/*.csv + quality log.

Rules (each counted in reports/data_quality_log.csv; nothing is silently
dropped -- invalid rows go to data/clean/movies_quarantine.csv):
  1. Exact duplicate rows: keep first, remove + count the rest.
  2. Invalid rating (outside 0-10 or missing): quarantine the row.
  3. Genre text: strip whitespace, normalise casing to Title Case.
  4. Missing director: fill with "Unknown" (row retained).
  5. Runtime <= 0: set to missing (row retained).
  6. Budget/revenue blank or 0: treat as unknown/missing (row retained;
     excluded from profit/ROI only).
Derived: primary_genre, genre_count, profit_usd, roi, rating_band,
budget_band. Also writes the exploded bridge data/clean/movie_genres.csv
(one row per movie-genre pair; a movie counts once at movie level and
once per genre at genre level).
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "movies_raw.csv"
CLEAN_DIR = ROOT / "data" / "clean"
LOG = ROOT / "reports" / "data_quality_log.csv"


def rating_band(r):
    return ("Poor" if r < 5.5 else "Average" if r < 6.5
            else "Good" if r < 7.5 else "Excellent")


def budget_band(b):
    if pd.isna(b):
        return None
    return "Low" if b < 20_000_000 else "Medium" if b < 60_000_000 else "High"


def main():
    log = []
    def record(issue, rule, n):
        log.append({"issue": issue, "rule_applied": rule, "rows_affected": int(n)})

    df = pd.read_csv(RAW, dtype={"genres": str, "director": str, "title": str})
    record("raw_rows_read", "rows read from data/raw/movies_raw.csv", len(df))

    dup_mask = df.duplicated(keep="first")
    record("exact_duplicate_rows", "keep first occurrence, remove exact duplicates", dup_mask.sum())
    df = df[~dup_mask].copy()

    bad_rating = df["rating"].isna() | (df["rating"] < 0) | (df["rating"] > 10)
    record("invalid_rating", "quarantine rows with rating outside 0-10", bad_rating.sum())
    quarantine = df[bad_rating].copy()
    quarantine["quarantine_reason"] = "rating outside 0-10"
    df = df[~bad_rating].copy()

    def normalise_genres(text):
        parts = [p.strip().title() for p in str(text).split("|") if p.strip()]
        return "|".join(dict.fromkeys(parts)) # de-dupe, keep order
    normalised = df["genres"].map(normalise_genres)
    record("inconsistent_genre_text", "strip whitespace and Title-Case each genre",
           (normalised != df["genres"]).sum())
    df["genres"] = normalised

    missing_director = df["director"].isna() | (df["director"].astype(str).str.strip() == "")
    record("missing_director", "fill missing director with 'Unknown'", missing_director.sum())
    df.loc[missing_director, "director"] = "Unknown"

    bad_runtime = df["runtime_min"].isna() | (df["runtime_min"] <= 0)
    record("invalid_runtime", "set runtime <= 0 to missing", bad_runtime.sum())
    df.loc[bad_runtime, "runtime_min"] = pd.NA

    for col in ("budget_usd", "revenue_usd"):
        missing = df[col].isna()
        zero = df[col] == 0
        record(f"missing_{col}", f"keep as unknown (missing), exclude from profit/ROI", missing.sum())
        record(f"zero_{col}", f"treat 0 as unknown (missing), exclude from profit/ROI", zero.sum())
        df.loc[zero, col] = pd.NA

    df["title"] = df["title"].str.strip()
    df["primary_genre"] = df["genres"].str.split("|").str[0]
    df["genre_count"] = df["genres"].str.count(r"\|") + 1
    known = df["budget_usd"].notna() & df["revenue_usd"].notna()
    df["profit_usd"] = pd.Series(pd.NA, index=df.index, dtype="Float64")
    df.loc[known, "profit_usd"] = df.loc[known, "revenue_usd"] - df.loc[known, "budget_usd"]
    df["roi"] = float("nan")
    df.loc[known, "roi"] = (df.loc[known, "profit_usd"] / df.loc[known, "budget_usd"]).round(4)
    df["rating_band"] = df["rating"].map(rating_band)
    df["budget_band"] = df["budget_usd"].map(budget_band)
    record("profit_unknown", "profit/ROI left missing where budget or revenue unknown", (~known).sum())
    record("clean_rows_written", "rows written to data/clean/movies_clean.csv", len(df))

    for col in ("runtime_min", "budget_usd", "revenue_usd", "profit_usd"):
        df[col] = df[col].astype("Int64")
    df = df.sort_values("movie_id").reset_index(drop=True)

    bridge = (df.assign(genre=df["genres"].str.split("|"))
               .explode("genre")[["movie_id", "genre"]]
               .sort_values(["movie_id", "genre"]).reset_index(drop=True))

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    LOG.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_DIR / "movies_clean.csv", index=False)
    bridge.to_csv(CLEAN_DIR / "movie_genres.csv", index=False)
    quarantine.to_csv(CLEAN_DIR / "movies_quarantine.csv", index=False)
    pd.DataFrame(log).to_csv(LOG, index=False)
    print(f"Clean movies: {len(df)} | bridge rows: {len(bridge)} | quarantined: {len(quarantine)}")
    print(pd.DataFrame(log).to_string(index=False))


if __name__ == "__main__":
    main()
