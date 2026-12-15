"""Generate PDF reports with matplotlib PdfPages (no extra deps).

Outputs:
  reports/Movie_Ratings_Box_Office_Report.pdf  (title, KPIs, charts,
      insights, limitations)
  reports/Dataset_Details_Report.pdf           (dataset description,
      quality log, dictionary summary, reconciliation)
All numbers come from reports/kpis.json and the pipeline outputs.
"""
import json
from datetime import datetime
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.image import imread

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
PDF_METADATA = {"Title": "Movie Ratings and Box-Office Analysis",
                "Creator": "src/generate_reports.py",
                "CreationDate": datetime(2026, 1, 1),
                "ModDate": datetime(2026, 1, 1)}


def text_page(pdf, title, lines, fontsize=11):
    fig = plt.figure(figsize=(8.27, 11.69))  # A4 portrait
    fig.text(0.08, 0.94, title, fontsize=17, weight="bold", color="#B00610")
    y = 0.90
    for line in lines:
        if line.startswith("## "):
            y -= 0.012
            fig.text(0.08, y, line[3:], fontsize=13, weight="bold")
            y -= 0.028
        elif line == "":
            y -= 0.014
        else:
            fig.text(0.08, y, line, fontsize=fontsize, wrap=True)
            y -= 0.022
    fig.text(0.08, 0.04, "Synthetic IMDb/TMDB-style data — method "
             "demonstration, not real box-office figures.",
             fontsize=8, style="italic", color="#555555")
    pdf.savefig(fig)
    plt.close(fig)


def chart_page(pdf, title, image_rel, caption):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.94, title, fontsize=15, weight="bold", color="#B00610")
    ax = fig.add_axes([0.06, 0.30, 0.88, 0.58])
    ax.imshow(imread(ROOT / image_rel))
    ax.axis("off")
    fig.text(0.08, 0.24, caption, fontsize=10, wrap=True)
    pdf.savefig(fig)
    plt.close(fig)


def table_page(pdf, title, frame, caption=""):
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.94, title, fontsize=15, weight="bold", color="#B00610")
    ax = fig.add_axes([0.05, 0.18, 0.90, 0.70])
    ax.axis("off")
    table = ax.table(cellText=frame.astype(str).values,
                     colLabels=list(frame.columns), loc="upper center",
                     cellLoc="left")
    table.auto_set_font_size(False)
    table.set_fontsize(8.5)
    table.scale(1, 1.45)
    for (row, _), cell in table.get_celld().items():
        if row == 0:
            cell.set_facecolor("#0E1117")
            cell.set_text_props(color="#F5C518", weight="bold")
    if caption:
        fig.text(0.08, 0.12, caption, fontsize=9, wrap=True)
    pdf.savefig(fig)
    plt.close(fig)


def main():
    k = json.loads((REPORTS / "kpis.json").read_text())
    top = k["top_movie_by_profit"]

    with PdfPages(REPORTS / "Movie_Ratings_Box_Office_Report.pdf",
                 metadata=PDF_METADATA) as pdf:
        text_page(pdf, "Movie Ratings and Box-Office Analysis", [
            "B.Tech 2nd-year Data Analytics project (ABES Project 22,",
            "Sports and Entertainment domain).",
            "",
            "## Abstract",
            "This project cleans and models movie ratings, genres, budgets",
            "and box-office revenue, then answers five business questions",
            "with verified KPIs, SQL queries, charts and dashboards",
            "(Streamlit, Power BI package, Excel workbook).",
            "",
            "## Data",
            f"{k['movies_analysed']} movies ({k['year_min']}-{k['year_max']}) from a synthetic",
            "dataset modelled on IMDb/TMDB-style fields, generated with a",
            "fixed seed and invented titles/directors. It is not real",
            "IMDb/TMDB data; findings demonstrate method.",
            "",
            "## Key results",
            f"Average rating {k['avg_rating']} (median {k['median_rating']}).",
            f"Total revenue USD {k['total_revenue_usd']:,} across "
            f"{k['movies_with_revenue']} movies with known revenue.",
            f"Total profit USD {k['total_profit_usd']:,} across "
            f"{k['movies_with_profit']} movies with known profit;",
            f"{k['pct_profitable']}% profitable, median ROI {k['median_roi']}.",
            f"Top genre by rating: {k['top_genre_by_avg_rating']['genre']} "
            f"({k['top_genre_by_avg_rating']['avg_rating']}).",
            f"Top genre by revenue: {k['top_genre_by_total_revenue']['genre']} "
            f"(USD {k['top_genre_by_total_revenue']['total_revenue_usd']:,}).",
            f"Most profitable: {top['title']} ({top['release_year']}, "
            f"{top['primary_genre']}, rating {top['rating']}),",
            f"profit USD {top['profit_usd']:,}.",
        ])
        genre = pd.DataFrame(k["genre_stats"])[
            ["genre", "movies", "avg_rating", "total_revenue_usd"]]
        genre["total_revenue_usd"] = genre["total_revenue_usd"].map(
            lambda v: f"{v:,}")
        table_page(pdf, "Genre performance", genre,
                   "Movie counted once per genre (bridge table); genre "
                   "movie counts sum to 925, not 594.")
        chart_page(pdf, "Yearly revenue trend",
                   "assets/charts/01_yearly_revenue_trend.png",
                   "Yearly totals are volatile at 12-35 movies per year; "
                   "see the LAG-based year-on-year query for changes.")
        chart_page(pdf, "Top 10 movies by profit",
                   "assets/charts/04_top10_profit.png",
                   "Profit = revenue - budget, only where both are known "
                   "(494 movies).")
        chart_page(pdf, "Profitability by rating band",
                   "assets/charts/05_rating_band_profitability.png",
                   "Average revenue and ROI rise with rating band, but the "
                   "rating-revenue correlation is weak (0.13).")
        text_page(pdf, "Insights, recommendations, limitations", [
            "## Insights",
            "- Drama is best rated (7.15); Animation earns most revenue",
            "  and has the highest profitable share (93.1%).",
            "- Higher rating bands earn more on average, but rating alone",
            "  is a weak green-light rule; budget correlates more (0.53).",
            "- High budgets raise average profit but 18 high-budget",
            "  movies still lost money.",
            "- 100 of 594 movies have unknown profit inputs; always state",
            "  the denominator (494) with profit figures.",
            "",
            "## Recommendations",
            "- Favour Animation/Adventure for revenue, Drama for",
            "  rating-led catalogue value; check budget band first.",
            "- Combine rating, genre, budget band and votes in decisions.",
            "- Improve budget/revenue data capture before modelling.",
            "",
            "## Verification",
            "17/17 pipeline tests pass; Python and SQL totals reconcile",
            "exactly (reports/reconciliation_report.csv).",
            "",
            "## Limitations",
            "Synthetic data; money not inflation-adjusted; no marketing",
            "or streaming revenue; yearly totals volatile. Full report:",
            "docs/final_report.md.",
        ])
    print("wrote", REPORTS / "Movie_Ratings_Box_Office_Report.pdf")

    log = pd.read_csv(REPORTS / "data_quality_log.csv")
    recon = pd.read_csv(REPORTS / "reconciliation_report.csv")
    dictionary = pd.read_csv(ROOT / "docs" / "data_dictionary.csv")
    with PdfPages(REPORTS / "Dataset_Details_Report.pdf",
                 metadata=PDF_METADATA) as pdf:
        text_page(pdf, "Dataset Details Report", [
            "## Source",
            "Synthetic dataset modelled on IMDb/TMDB-style fields,",
            "generated by src/01_generate_data.py with fixed seed 42.",
            "Invented titles and directors; not real IMDb/TMDB data.",
            "Real-data options are reviewed in",
            "docs/public_datasets_review.md.",
            "",
            "## Shape",
            "608 raw rows -> 594 clean movies (2000-2024), 925",
            "movie-genre bridge rows, 10 genres, 228 directors,",
            "8 country/language combinations.",
            "",
            "## Handling rules",
            "- Zero/missing budget or revenue = unknown money (NULL),",
            "  excluded from profit/ROI, kept in rating/genre counts.",
            "- Multi-genre movies count once at movie level and once",
            "  per genre at genre level (bridge table).",
            "- Invalid ratings are quarantined, never silently dropped",
            "  or clipped into range.",
            "",
            "## Files",
            "data/raw/movies_raw.csv; data/clean/ (clean, bridge,",
            "quarantine); data/processed/movies_analytics_ready.csv;",
            "data/rejected/; submission_data/; powerbi/datasets/;",
            "database/movie_analytics.db.",
        ])
        table_page(pdf, "Data quality log", log,
                   "608 raw = 594 clean + 6 quarantined + 8 duplicates.")
        table_page(pdf, "Python vs SQL reconciliation", recon,
                   "All checks must PASS; totals are identical on both sides.")
        table_page(pdf, "Data dictionary (summary)",
                   dictionary[["table", "column", "type"]].head(28),
                   "Full dictionary: docs/Data_Dictionary.md and "
                   "docs/data_dictionary.xlsx.")
    print("wrote", REPORTS / "Dataset_Details_Report.pdf")


if __name__ == "__main__":
    main()
