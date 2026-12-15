"""Reconcile Python (pandas) totals against SQL (SQLite) totals.

Writes reports/reconciliation_report.csv with one row per metric:
metric, python_value, sql_value, difference, status (PASS/FAIL).
Requires database/movie_analytics.db (run src/03_load_and_query.py first).
"""
import sqlite3
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database" / "movie_analytics.db"
OUT = ROOT / "reports" / "reconciliation_report.csv"
TOL = 0.01


def main():
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")
    bridge = pd.read_csv(ROOT / "data" / "clean" / "movie_genres.csv")
    conn = sqlite3.connect(DB)

    def sql_one(query):
        return conn.execute(query).fetchone()[0]

    genre_py = (bridge.merge(movies, on="movie_id")
                .groupby("genre")["rating"].mean())
    rows = []

    def check(metric, py, sql):
        diff = abs(float(py) - float(sql))
        rows.append({"metric": metric, "python_value": py, "sql_value": sql,
                     "difference": round(diff, 6),
                     "status": "PASS" if diff <= TOL else "FAIL"})

    check("movies_analysed", len(movies),
          sql_one("SELECT COUNT(*) FROM fact_movie"))
    check("bridge_rows", len(bridge),
          sql_one("SELECT COUNT(*) FROM bridge_movie_genre"))
    check("total_revenue_usd", int(movies["revenue_usd"].sum()),
          sql_one("SELECT SUM(revenue_usd) FROM fact_movie"))
    check("total_profit_usd", int(movies["profit_usd"].sum()),
          sql_one("SELECT SUM(profit_usd) FROM fact_movie"))
    check("avg_rating", round(movies["rating"].mean(), 4),
          round(sql_one("SELECT AVG(rating) FROM fact_movie"), 4))
    check("movies_with_profit", int(movies["profit_usd"].notna().sum()),
          sql_one("SELECT COUNT(profit_usd) FROM fact_movie"))
    for genre in ["Drama", "Animation", "Action"]:
        check(f"avg_rating_{genre.lower()}", round(genre_py[genre], 4),
              round(sql_one(
                  "SELECT AVG(f.rating) FROM fact_movie f "
                  "JOIN bridge_movie_genre b ON b.movie_id = f.movie_id "
                  f"WHERE b.genre = '{genre}'"), 4))
    conn.close()

    report = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    report.to_csv(OUT, index=False)
    print(report.to_string(index=False))
    if (report["status"] == "FAIL").any():
        raise SystemExit("Reconciliation FAILED")
    print(f"All {len(report)} reconciliation checks PASS -> {OUT}")


if __name__ == "__main__":
    main()
