"""Build the reference-style data layer from the cleaned outputs.

Creates:
  data/processed/movies_analytics_ready.csv  (clean data + derived columns)
  data/rejected/rejected_movies.csv          (quarantined rows, with reason)
  data/reports/data_quality_log.csv          (copy of the cleaning log)
  data/reports/sql_exports/*.csv             (copies of SQL query results)
  submission_data/Movie_Ratings_Cleaned_Dataset.csv
  submission_data/Movie_Ratings_Raw_Dataset.csv
Run after src/02_clean_data.py and src/03_load_and_query.py.
"""
import shutil
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def main():
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")
    ready = movies.copy()
    ready["decade"] = (ready["release_year"] // 10) * 10
    ready["is_profitable"] = ready["profit_usd"].gt(0).where(
        ready["profit_usd"].notna())
    ready["revenue_per_vote"] = (ready["revenue_usd"] / ready["votes"]).round(2)
    ready["profit_margin_pct"] = (100 * ready["profit_usd"]
                                  / ready["revenue_usd"]).round(2)
    out = ROOT / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    ready.to_csv(out / "movies_analytics_ready.csv", index=False)
    print(f"data/processed/movies_analytics_ready.csv: {len(ready)} rows")

    rejected = ROOT / "data" / "rejected"
    rejected.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "data" / "clean" / "movies_quarantine.csv",
                    rejected / "rejected_movies.csv")
    (rejected / "README.md").write_text(
        "# Rejected rows\n\nRows quarantined during cleaning (invalid rating "
        "outside 0-10), copied from `data/clean/movies_quarantine.csv`. "
        "They are excluded from every KPI but kept here with their reason "
        "so no row is silently dropped. Counts reconcile as: raw rows = "
        "clean rows + rejected rows + exact duplicates removed "
        "(see `reports/data_quality_log.csv`).\n", encoding="utf-8")
    print("data/rejected/rejected_movies.csv + README.md")

    reports = ROOT / "data" / "reports"
    (reports / "sql_exports").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "reports" / "data_quality_log.csv",
                    reports / "data_quality_log.csv")
    for csv in sorted((ROOT / "reports" / "query_results").glob("*.csv")):
        shutil.copyfile(csv, reports / "sql_exports" / csv.name)
    print("data/reports/data_quality_log.csv + sql_exports/")

    submission = ROOT / "submission_data"
    submission.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "data" / "clean" / "movies_clean.csv",
                    submission / "Movie_Ratings_Cleaned_Dataset.csv")
    shutil.copyfile(ROOT / "data" / "raw" / "movies_raw.csv",
                    submission / "Movie_Ratings_Raw_Dataset.csv")
    print("submission_data/ cleaned + raw dataset CSVs")


if __name__ == "__main__":
    main()
