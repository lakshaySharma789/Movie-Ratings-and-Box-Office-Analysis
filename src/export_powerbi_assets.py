"""Export Power BI-ready star-schema CSVs into powerbi/datasets/.

Tables: dim_movie, dim_genre, dim_year, bridge_movie_genre,
fact_movie_performance (the fact_movie table under a report-friendly
name), and vw_movie_analytics_full (flat view for quick visuals).
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "powerbi" / "datasets"


def main():
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")
    bridge = pd.read_csv(ROOT / "data" / "clean" / "movie_genres.csv")
    OUT.mkdir(parents=True, exist_ok=True)

    tables = {
        "dim_movie": movies[["movie_id", "title", "release_date", "director",
                             "country", "language", "primary_genre"]],
        "dim_genre": bridge[["genre"]].drop_duplicates().sort_values("genre"),
        "dim_year": (movies[["release_year"]].drop_duplicates()
                     .assign(decade=lambda d: (d["release_year"] // 10) * 10)
                     .sort_values("release_year")),
        "bridge_movie_genre": bridge,
        "fact_movie_performance": movies[[
            "movie_id", "release_year", "runtime_min", "budget_usd",
            "revenue_usd", "profit_usd", "roi", "rating", "votes",
            "rating_band", "budget_band"]],
        "vw_movie_analytics_full": movies.assign(
            decade=(movies["release_year"] // 10) * 10),
    }
    for name, frame in tables.items():
        frame.to_csv(OUT / f"{name}.csv", index=False)
        print(f"powerbi/datasets/{name}.csv: {len(frame)} rows")


if __name__ == "__main__":
    main()
