"""Compute KPIs (reports/kpis.json) and 4 SVG charts (reports/charts/).

Assumptions (also in docs/00_Problem_Statement.md):
  - Zero/missing budget or revenue = unknown money, not zero.
  - Profit/ROI only where both budget and revenue are known (> 0).
  - Movie-level KPIs count a multi-genre movie once; genre-level KPIs
    count it once per genre (via data/clean/movie_genres.csv).
  - Top genre by rating requires at least 20 movies.
  - Money is USD, not inflation-adjusted. Charts are SVG (UTF-8 text)
    instead of PNG so every committed file stays text for GitHub.
"""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "reports" / "charts"


def main():
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")
    bridge = pd.read_csv(ROOT / "data" / "clean" / "movie_genres.csv")
    genre = bridge.merge(movies, on="movie_id", how="left")

    genre_stats = (genre.groupby("genre")
                  .agg(movies=("movie_id", "count"), avg_rating=("rating", "mean"),
                        avg_revenue_usd=("revenue_usd", "mean"),
                        total_revenue_usd=("revenue_usd", "sum"),
                        avg_profit_usd=("profit_usd", "mean"))
                  .reset_index().sort_values("avg_rating", ascending=False))
    eligible = genre_stats[genre_stats["movies"] >= 20]
    top_genre_rating = eligible.iloc[0]
    top_genre_revenue = genre_stats.sort_values("total_revenue_usd", ascending=False).iloc[0]
    top10 = movies.nlargest(10, "profit_usd")
    known_profit = movies.dropna(subset=["profit_usd"])

    kpis = {
        "movies_analysed": int(len(movies)),
        "year_min": int(movies["release_year"].min()),
        "year_max": int(movies["release_year"].max()),
        "avg_rating": round(float(movies["rating"].mean()), 2),
        "median_rating": round(float(movies["rating"].median()), 2),
        "total_revenue_usd": int(movies["revenue_usd"].sum()),
        "movies_with_revenue": int(movies["revenue_usd"].count()),
        "avg_revenue_usd": int(movies["revenue_usd"].mean()),
        "total_profit_usd": int(movies["profit_usd"].sum()),
        "movies_with_profit": int(movies["profit_usd"].count()),
        "avg_profit_usd": int(movies["profit_usd"].mean()),
        "median_roi": round(float(movies["roi"].median()), 3),
        "pct_profitable": round(100 * float((known_profit["profit_usd"] > 0).mean()), 1),
        "top_genre_by_avg_rating": {
            "genre": str(top_genre_rating["genre"]),
            "avg_rating": round(float(top_genre_rating["avg_rating"]), 2),
            "movies": int(top_genre_rating["movies"])},
        "top_genre_by_total_revenue": {
            "genre": str(top_genre_revenue["genre"]),
            "total_revenue_usd": int(top_genre_revenue["total_revenue_usd"]),
            "movies": int(top_genre_revenue["movies"])},
        "top_movie_by_profit": {
            "title": str(top10.iloc[0]["title"]),
            "release_year": int(top10.iloc[0]["release_year"]),
            "primary_genre": str(top10.iloc[0]["primary_genre"]),
            "rating": float(top10.iloc[0]["rating"]),
            "profit_usd": int(top10.iloc[0]["profit_usd"])},
        "top10_by_profit": [
            {"title": str(r.title), "release_year": int(r.release_year),
             "primary_genre": str(r.primary_genre), "rating": float(r.rating),
             "budget_usd": int(r.budget_usd), "revenue_usd": int(r.revenue_usd),
             "profit_usd": int(r.profit_usd)}
            for r in top10.itertuples()],
        "genre_stats": [
            {"genre": str(r.genre), "movies": int(r.movies),
             "avg_rating": round(float(r.avg_rating), 2),
             "avg_revenue_usd": int(r.avg_revenue_usd),
             "total_revenue_usd": int(r.total_revenue_usd)}
            for r in genre_stats.itertuples()],
    }
    (ROOT / "reports" / "kpis.json").write_text(
        json.dumps(kpis, indent=2) + "\n", encoding="utf-8")

    CHARTS.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.figsize": (9, 5), "axes.titlesize": 13,
                         "svg.hashsalt": "movie-box-office"}) # deterministic SVG ids

    # Chart 1: yearly trend (BQ2)
    yearly = movies.groupby("release_year").agg(
        revenue=("revenue_usd", "sum"), rating=("rating", "mean")).reset_index()
    fig, ax1 = plt.subplots()
    ax1.bar(yearly["release_year"], yearly["revenue"] / 1e9, color="#4C78A8", alpha=0.75)
    ax1.set_xlabel("Release year"); ax1.set_ylabel("Total revenue (billion USD)")
    ax2 = ax1.twinx()
    ax2.plot(yearly["release_year"], yearly["rating"], color="#E45756", marker="o", ms=3)
    ax2.set_ylabel("Average rating (0-10)"); ax2.set_ylim(5.5, 8)
    ax1.set_title("Yearly box-office revenue and average rating")
    fig.tight_layout(); fig.savefig(CHARTS / "01_yearly_trend.svg", metadata={"Date": None}); plt.close(fig)

    # Chart 2: genre rating vs revenue (BQ1)
    gs = genre_stats.sort_values("avg_rating")
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 5))
    a.barh(gs["genre"], gs["avg_rating"], color="#54A24B")
    a.set_xlabel("Average rating (0-10)"); a.set_title("Average rating by genre")
    a.set_xlim(0, 8)
    b.barh(gs["genre"], gs["avg_revenue_usd"] / 1e6, color="#4C78A8")
    b.set_xlabel("Average revenue (million USD)"); b.set_title("Average revenue by genre")
    fig.suptitle("Genre performance (movie counted once per genre)")
    fig.tight_layout(); fig.savefig(CHARTS / "02_genre_rating_revenue.svg", metadata={"Date": None}); plt.close(fig)

    # Chart 3: top 10 by profit (BQ3)
    t10 = top10.sort_values("profit_usd")
    fig, ax = plt.subplots()
    ax.barh(t10["title"], t10["profit_usd"] / 1e6, color="#F58518")
    ax.set_xlabel("Profit (million USD)"); ax.set_ylabel("Movie")
    ax.set_title("Top 10 movies by profit (revenue - budget)")
    fig.tight_layout(); fig.savefig(CHARTS / "03_top10_profit.svg", metadata={"Date": None}); plt.close(fig)

    # Chart 4: rating band problem area (BQ4)
    order = ["Poor", "Average", "Good", "Excellent"]
    bands = (movies.groupby("rating_band")
            .agg(avg_profit=("profit_usd", "mean"), movies=("movie_id", "count"))
            .reindex(order))
    fig, ax = plt.subplots()
    colours = ["#E45756" if v < bands["avg_profit"].max() else "#54A24B"
               for v in bands["avg_profit"]]
    ax.bar(bands.index, bands["avg_profit"] / 1e6, color=colours)
    for i, (band, row) in enumerate(bands.iterrows()):
        ax.text(i, row["avg_profit"] / 1e6, f"n={int(row['movies'])}",
                ha="center", va="bottom")
    ax.set_xlabel("Rating band"); ax.set_ylabel("Average profit (million USD)")
    ax.set_title("Average profit by rating band (do higher ratings earn more?)")
    fig.tight_layout(); fig.savefig(CHARTS / "04_rating_band_profit.svg", metadata={"Date": None}); plt.close(fig)

    print(json.dumps({k: kpis[k] for k in
          ["movies_analysed", "avg_rating", "total_revenue_usd", "total_profit_usd",
           "pct_profitable", "top_genre_by_avg_rating", "top_movie_by_profit"]}, indent=2))


if __name__ == "__main__":
    main()
