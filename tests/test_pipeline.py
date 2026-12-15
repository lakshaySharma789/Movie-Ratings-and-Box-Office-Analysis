"""Pipeline tests. Print PASS/FAIL per test, save
reports/test_results.csv, exit non-zero if any test fails.

Run: python3 tests/test_pipeline.py (after steps 01-04)
"""
import csv
import sqlite3
import subprocess
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS = []


def check(name, condition, detail=""):
    RESULTS.append({"test": name, "result": "PASS" if condition else "FAIL",
                    "detail": detail})
    print(f"{'PASS' if condition else 'FAIL'}: {name} {detail}")


def main():
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")
    bridge = pd.read_csv(ROOT / "data" / "clean" / "movie_genres.csv")
    raw = pd.read_csv(ROOT / "data" / "raw" / "movies_raw.csv")
    quarantine = pd.read_csv(ROOT / "data" / "clean" / "movies_quarantine.csv")

    check("no_duplicate_movie_keys", movies["movie_id"].is_unique,
          f"({len(movies)} clean movies)")
    check("no_duplicate_bridge_pairs",
          not bridge.duplicated(subset=["movie_id", "genre"]).any(),
          f"({len(bridge)} bridge rows)")
    required = ["movie_id", "title", "release_year", "rating", "genres"]
    check("no_missing_required_fields", movies[required].notna().all().all())
    check("rating_range_0_10", movies["rating"].between(0, 10).all())
    check("year_range", movies["release_year"].between(2000, 2024).all())
    check("money_positive_or_missing",
          (movies["budget_usd"].dropna() > 0).all()
          and (movies["revenue_usd"].dropna() > 0).all(),
          "(zero budget/revenue must be unknown/missing)")
    check("runtime_positive_or_missing", (movies["runtime_min"].dropna() > 0).all())
    known = movies.dropna(subset=["budget_usd", "revenue_usd"])
    check("profit_definition",
          ((known["revenue_usd"] - known["budget_usd"]) == known["profit_usd"]).all()
          and movies.loc[movies["budget_usd"].isna() | movies["revenue_usd"].isna(),
                         "profit_usd"].isna().all(),
          f"({len(known)} movies with known profit)")
    check("raw_reconciles_to_clean_plus_quarantine_plus_duplicates",
          len(raw) == len(movies) + len(quarantine) + 8,
          f"(raw {len(raw)} = clean {len(movies)} + quarantine {len(quarantine)} + 8 duplicates)")
    check("every_bridge_movie_exists",
          bridge["movie_id"].isin(movies["movie_id"]).all())
    check("every_movie_has_a_genre",
          movies["movie_id"].isin(bridge["movie_id"]).all())

    # SQL checks: build DB if needed, then compare Python vs SQL totals.
    db = ROOT / "database" / "movie_analytics.db"
    if not db.exists():
        db = ROOT / "data" / "movies.db"
    if not db.exists():
        subprocess.run([sys.executable, str(ROOT / "src" / "03_load_and_query.py")],
                       check=True)
    conn = sqlite3.connect(db)
    sql = pd.read_sql_query(
        "SELECT COUNT(*) AS movies, SUM(revenue_usd) AS revenue, "
        "SUM(profit_usd) AS profit FROM fact_movie", conn).iloc[0]
    check("python_total_equals_sql_total",
          int(sql["movies"]) == len(movies)
          and abs(float(sql["revenue"]) - float(movies["revenue_usd"].sum())) < 0.01
          and abs(float(sql["profit"]) - float(movies["profit_usd"].sum())) < 0.01,
          f"(SQL revenue {int(sql['revenue']):,}, profit {int(sql['profit']):,})")
    orphans = conn.execute(
        "SELECT COUNT(*) FROM fact_movie f "
        "LEFT JOIN dim_movie d ON d.movie_id = f.movie_id "
        "LEFT JOIN dim_year y ON y.release_year = f.release_year "
        "WHERE d.movie_id IS NULL OR y.release_year IS NULL").fetchone()[0]
    check("every_fact_row_has_dimension", orphans == 0, f"({orphans} orphans)")
    bridge_orphans = conn.execute(
        "SELECT COUNT(*) FROM bridge_movie_genre b "
        "LEFT JOIN dim_genre g ON g.genre = b.genre WHERE g.genre IS NULL").fetchone()[0]
    check("every_bridge_row_has_genre_dimension", bridge_orphans == 0)
    q1 = pd.read_csv(ROOT / "reports" / "query_results" / "Q1_genre_rating_revenue.csv")
    conn.close()

    # Manual verification: recompute avg rating/revenue for 3 genres with
    # the plain csv module (independent of pandas/SQL) and compare to Q1.
    by_id = {}
    with open(ROOT / "data" / "clean" / "movies_clean.csv", newline="") as f:
        for row in csv.DictReader(f):
            by_id[row["movie_id"]] = row
    for genre in ["Drama", "Animation", "Action"]:
        ratings, revenues = [], []
        with open(ROOT / "data" / "clean" / "movie_genres.csv", newline="") as f:
            for row in csv.DictReader(f):
                if row["genre"] == genre:
                    movie = by_id[row["movie_id"]]
                    ratings.append(float(movie["rating"]))
                    if movie["revenue_usd"]:
                        revenues.append(float(movie["revenue_usd"]))
        manual_rating = sum(ratings) / len(ratings)
        manual_revenue = sum(revenues) / len(revenues)
        sql_row = q1[q1["genre"] == genre].iloc[0]
        check(f"manual_genre_average_{genre.lower()}",
              abs(manual_rating - float(sql_row["avg_rating"])) < 0.01
              and abs(manual_revenue - float(sql_row["avg_revenue_usd"])) < 1.0,
              f"(manual avg rating {manual_rating:.2f} over {len(ratings)} movies, "
              f"avg revenue USD {manual_revenue:,.0f})")

    out = ROOT / "reports" / "test_results.csv"
    pd.DataFrame(RESULTS).to_csv(out, index=False)
    failed = [r for r in RESULTS if r["result"] == "FAIL"]
    print(f"\n{len(RESULTS) - len(failed)}/{len(RESULTS)} tests PASS; results -> {out}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
