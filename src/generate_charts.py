"""Generate PNG charts and the star-schema diagram into assets/.

Reads data/clean/ and writes:
  assets/charts/01_yearly_revenue_trend.png
  assets/charts/02_avg_rating_by_genre.png
  assets/charts/03_revenue_by_genre.png
  assets/charts/04_top10_profit.png
  assets/charts/05_rating_band_profitability.png
  assets/charts/06_budget_vs_revenue.png
  assets/diagrams/star_schema_diagram.png
Deterministic: same input data gives the same charts.
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CHARTS = ROOT / "assets" / "charts"
DIAGRAMS = ROOT / "assets" / "diagrams"
PALETTE = ["#E50914", "#F5C518", "#2E86AB", "#7FB069", "#9B5DE5",
           "#F15BB5", "#00BBF9", "#8AC926", "#FF7B00", "#6C757D"]
plt.rcParams.update({"figure.dpi": 150, "axes.titlesize": 12,
                     "axes.labelsize": 10, "font.size": 9})


def save(fig, name):
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(CHARTS / name, metadata={"Software": None})
    plt.close(fig)
    print("wrote", CHARTS / name)


def main():
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")
    bridge = pd.read_csv(ROOT / "data" / "clean" / "movie_genres.csv")
    gv = bridge.merge(movies, on="movie_id", how="inner")

    yearly = movies.groupby("release_year")["revenue_usd"].sum() / 1e9
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(yearly.index, yearly.values, marker="o", color=PALETTE[0])
    ax.fill_between(yearly.index, yearly.values, alpha=0.15, color=PALETTE[0])
    ax.set(title="Total box-office revenue by release year",
           xlabel="Release year", ylabel="Revenue (USD billions)")
    ax.grid(alpha=0.3)
    save(fig, "01_yearly_revenue_trend.png")

    genre_rating = gv.groupby("genre")["rating"].mean().sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(genre_rating.index, genre_rating.values, color=PALETTE[2])
    ax.set(title="Average rating by genre (movie counted once per genre)",
           xlabel="Average rating (0-10)", xlim=(0, 10))
    for i, v in enumerate(genre_rating.values):
        ax.text(v + 0.1, i, f"{v:.2f}", va="center")
    save(fig, "02_avg_rating_by_genre.png")

    genre_rev = (gv.groupby("genre")["revenue_usd"].sum() / 1e9).sort_values()
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.barh(genre_rev.index, genre_rev.values, color=PALETTE[3])
    ax.set(title="Total revenue by genre (movie counted once per genre)",
           xlabel="Revenue (USD billions)")
    save(fig, "03_revenue_by_genre.png")

    top = movies.nlargest(10, "profit_usd").sort_values("profit_usd")
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.barh(top["title"], top["profit_usd"] / 1e9, color=PALETTE[1],
            edgecolor="#333333", linewidth=0.5)
    ax.set(title="Top 10 movies by profit (revenue - budget, both known)",
           xlabel="Profit (USD billions)")
    save(fig, "04_top10_profit.png")

    order = ["Poor", "Average", "Good", "Excellent"]
    bands = movies.groupby("rating_band").agg(
        avg_profit=("profit_usd", "mean"), avg_roi=("roi", "mean")).reindex(order)
    fig, ax1 = plt.subplots(figsize=(8, 4.5))
    ax1.bar(bands.index, bands["avg_profit"] / 1e6, color=PALETTE[4], alpha=0.85,
            label="Avg profit (USD millions)")
    ax1.set(title="Profitability by rating band", xlabel="Rating band",
            ylabel="Average profit (USD millions)")
    ax2 = ax1.twinx()
    ax2.plot(bands.index, bands["avg_roi"], color=PALETTE[0], marker="o",
             label="Avg ROI")
    ax2.set_ylabel("Average ROI")
    save(fig, "05_rating_band_profitability.png")

    known = movies.dropna(subset=["budget_usd", "revenue_usd"])
    fig, ax = plt.subplots(figsize=(8, 5))
    sc = ax.scatter(known["budget_usd"] / 1e6, known["revenue_usd"] / 1e9,
                    c=known["rating"], cmap="viridis", s=22, alpha=0.75)
    lim = max(known["budget_usd"].max() / 1e6, known["revenue_usd"].max() / 1e9)
    ax.plot([0, lim], [0, lim / 1000], color=PALETTE[0], linestyle="--",
            label="Break-even (revenue = budget)")
    ax.set(title="Budget vs revenue (colour = rating)",
           xlabel="Budget (USD millions)", ylabel="Revenue (USD billions)")
    fig.colorbar(sc, ax=ax, label="Rating")
    ax.legend(loc="upper left")
    save(fig, "06_budget_vs_revenue.png")

    draw_star_schema()


def draw_star_schema():
    """Render the star schema as boxes and lines with matplotlib."""
    DIAGRAMS.mkdir(parents=True, exist_ok=True)
    tables = {
        "fact_movie": (0.38, 0.38, ["movie_id (PK/FK)", "release_year (FK)",
                                    "runtime_min", "budget_usd", "revenue_usd",
                                    "profit_usd", "roi", "rating", "votes",
                                    "rating_band", "budget_band"]),
        "dim_movie": (0.02, 0.68, ["movie_id (PK)", "title", "release_date",
                                   "director", "country", "language",
                                   "primary_genre"]),
        "dim_year": (0.72, 0.72, ["release_year (PK)", "decade"]),
        "bridge_movie_genre": (0.05, 0.05, ["movie_id (PK/FK)", "genre (PK/FK)"]),
        "dim_genre": (0.72, 0.08, ["genre (PK)"]),
    }
    fig, ax = plt.subplots(figsize=(11, 7))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title("Star schema — Movie Ratings and Box-Office Analysis",
                 fontsize=14, weight="bold")
    centres = {}
    for name, (x, y, cols) in tables.items():
        h = 0.045 * (len(cols) + 1)
        w = 0.26
        colour = "#F5C518" if name == "fact_movie" else "#DCE9F5"
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=colour,
                                   edgecolor="#333333", linewidth=1.2))
        ax.text(x + w / 2, y + h - 0.028, name, ha="center", weight="bold",
                fontsize=10)
        for i, col in enumerate(cols):
            ax.text(x + 0.012, y + h - 0.07 - i * 0.04, col, fontsize=8.5)
        centres[name] = (x + w / 2, y + h / 2)
    for a, b in [("dim_movie", "fact_movie"), ("dim_year", "fact_movie"),
                 ("bridge_movie_genre", "fact_movie"),
                 ("bridge_movie_genre", "dim_genre")]:
        ax.annotate("", xy=centres[b], xytext=centres[a],
                    arrowprops=dict(arrowstyle="->", color="#555555"))
    fig.tight_layout()
    fig.savefig(DIAGRAMS / "star_schema_diagram.png",
                metadata={"Software": None})
    plt.close(fig)
    print("wrote", DIAGRAMS / "star_schema_diagram.png")


if __name__ == "__main__":
    main()
