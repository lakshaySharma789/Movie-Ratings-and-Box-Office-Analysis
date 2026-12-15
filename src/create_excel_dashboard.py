"""Build the Excel dashboard workbook and data-dictionary workbook.

Outputs:
  excel/movie_analysis_dashboard.xlsx  (Dashboard, Genre Pivot, Year Pivot,
      Top 10 Profit, Rating Bands, Budget Bands, Clean Data Sample)
  docs/data_dictionary.xlsx
Values come from reports/kpis.json, reports/excel_pivots/*.csv and
data/clean/ so the workbook always matches the verified pipeline output.
"""
import io
import json
import re
import zipfile
from datetime import datetime
from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
HEADER_FILL = PatternFill("solid", fgColor="0E1117")
HEADER_FONT = Font(name="Calibri", bold=True, color="F5C518", size=11)
TITLE_FONT = Font(name="Calibri", bold=True, color="E50914", size=16)
SUB_FONT = Font(name="Calibri", italic=True, color="555555", size=10)
KPI_LABEL = Font(name="Calibri", bold=True, size=11)
KPI_VALUE = Font(name="Calibri", bold=True, color="E50914", size=13)
FIXED_DATE = datetime(2026, 1, 1)
MONEY = '#,##0'
MONEY_USD = '"USD" #,##0'


def style_header(ws, row, ncols):
    for col in range(1, ncols + 1):
        cell = ws.cell(row=row, column=col)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row].height = 22


def write_table(ws, frame, start_row=1, money_cols=(), decimal_cols=()):
    for j, col in enumerate(frame.columns, start=1):
        ws.cell(row=start_row, column=j, value=col)
    style_header(ws, start_row, len(frame.columns))
    for i, (_, record) in enumerate(frame.iterrows(), start=start_row + 1):
        for j, col in enumerate(frame.columns, start=1):
            cell = ws.cell(row=i, column=j, value=record[col])
            if col in money_cols:
                cell.number_format = MONEY
            elif col in decimal_cols:
                cell.number_format = '0.00'
    ws.freeze_panes = ws.cell(row=start_row + 1, column=1).coordinate
    ws.auto_filter.ref = (f"A{start_row}:"
                          f"{get_column_letter(len(frame.columns))}"
                          f"{start_row + len(frame)}")
    for j, col in enumerate(frame.columns, start=1):
        width = max(13, min(34, len(str(col)) + 4))
        ws.column_dimensions[get_column_letter(j)].width = width
    return start_row + len(frame)


def add_bar(ws, title, data_col, cat_col, rows, anchor, money=False):
    chart = BarChart()
    chart.title = title
    chart.style = 10
    chart.height, chart.width = 7.5, 14
    data = Reference(ws, min_col=data_col, min_row=1, max_row=rows)
    cats = Reference(ws, min_col=cat_col, min_row=2, max_row=rows)
    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    chart.legend = None
    if money:
        chart.y_axis.number_format = '#,##0'
    ws.add_chart(chart, anchor)


def save_workbook(wb, out):
    """Save with fixed timestamps so rebuilds are byte-stable."""
    wb.properties.created = FIXED_DATE
    wb.properties.modified = FIXED_DATE
    buffer = io.BytesIO()
    wb.save(buffer)
    buffer.seek(0)
    with zipfile.ZipFile(buffer) as src, \
            zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            info = zipfile.ZipInfo(item.filename,
                                   date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = item.external_attr
            data = src.read(item.filename)
            if item.filename == "docProps/core.xml":
                # openpyxl stamps 'modified' at save time; pin it.
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]+",
                              rb"\g<1>2026-01-01T00:00:00Z", data)
            dst.writestr(info, data)


def build_dashboard():
    kpis = json.loads((ROOT / "reports" / "kpis.json").read_text())
    pivots = ROOT / "reports" / "excel_pivots"
    genre = pd.read_csv(pivots / "pivot_genre.csv")
    year = pd.read_csv(pivots / "pivot_year.csv")
    top10 = pd.read_csv(pivots / "pivot_top10_profit.csv")
    rating_bands = pd.read_csv(pivots / "pivot_rating_band.csv")
    budget_bands = pd.read_csv(pivots / "pivot_budget_band.csv")
    movies = pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")

    wb = Workbook()

    # --- Dashboard sheet ---
    ws = wb.active
    ws.title = "Dashboard"
    ws.sheet_properties.tabColor = "E50914"
    ws["A1"] = "Movie Ratings and Box-Office Analysis"
    ws["A1"].font = TITLE_FONT
    ws["A2"] = ("Synthetic IMDb/TMDB-style data (invented titles/directors, "
                "fixed seed) — not real IMDb/TMDB data. Values from "
                "reports/kpis.json.")
    ws["A2"].font = SUB_FONT
    kpi_rows = [
        ("Movies analysed", kpis["movies_analysed"], '#,##0'),
        ("Release years", f"{kpis['year_min']}–{kpis['year_max']}", None),
        ("Average rating", kpis["avg_rating"], '0.00'),
        ("Median rating", kpis["median_rating"], '0.00'),
        ("Total revenue (USD)", kpis["total_revenue_usd"], MONEY_USD),
        ("Movies with known revenue", kpis["movies_with_revenue"], '#,##0'),
        ("Total profit (USD)", kpis["total_profit_usd"], MONEY_USD),
        ("Movies with known profit", kpis["movies_with_profit"], '#,##0'),
        ("% profitable (known profit)", kpis["pct_profitable"] / 100, '0.0%'),
        ("Median ROI", kpis["median_roi"], '0.00'),
        ("Top genre by average rating",
         f"{kpis['top_genre_by_avg_rating']['genre']} "
         f"({kpis['top_genre_by_avg_rating']['avg_rating']})", None),
        ("Top genre by total revenue",
         f"{kpis['top_genre_by_total_revenue']['genre']} "
         f"(USD {kpis['top_genre_by_total_revenue']['total_revenue_usd']:,})", None),
        ("Most profitable movie",
         f"{kpis['top_movie_by_profit']['title']} "
         f"({kpis['top_movie_by_profit']['release_year']}, "
         f"USD {kpis['top_movie_by_profit']['profit_usd']:,})", None),
    ]
    ws["A4"] = "KPI"
    ws["B4"] = "Value"
    style_header(ws, 4, 2)
    for i, (label, value, fmt) in enumerate(kpi_rows, start=5):
        ws.cell(row=i, column=1, value=label).font = KPI_LABEL
        cell = ws.cell(row=i, column=2, value=value)
        cell.font = KPI_VALUE
        if fmt:
            cell.number_format = fmt
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 52
    note_row = 5 + len(kpi_rows) + 1
    ws.cell(row=note_row, column=1,
            value=("Cross-check: SUM of revenue/profit on 'Clean Data Sample' "
                   "is a sample only; full totals reconcile in "
                   "reports/reconciliation_report.csv.")).font = SUB_FONT

    # --- Pivot sheets with charts ---
    ws = wb.create_sheet("Genre Pivot")
    end = write_table(ws, genre, money_cols=("avg_revenue_usd", "total_revenue_usd"),
                      decimal_cols=("avg_rating",))
    add_bar(ws, "Average rating by genre", 3, 1, end, f"A{end + 2}")
    add_bar(ws, "Total revenue by genre (USD)", 5, 1, end, f"A{end + 18}",
            money=True)

    ws = wb.create_sheet("Year Pivot")
    end = write_table(ws, year)
    chart = LineChart()
    chart.title = "Total revenue by release year"
    chart.style = 10
    chart.height, chart.width = 7.5, 15
    # pivot_year columns: release_year, movies, avg_rating, totals...
    money_col = [c for c in year.columns if "revenue" in c][-1]
    col_idx = list(year.columns).index(money_col) + 1
    chart.add_data(Reference(ws, min_col=col_idx, min_row=1, max_row=end),
                   titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=2, max_row=end))
    chart.legend = None
    ws.add_chart(chart, f"A{end + 2}")

    ws = wb.create_sheet("Top 10 Profit")
    end = write_table(ws, top10,
                      money_cols=tuple(c for c in top10.columns
                                       if c.endswith("_usd")))
    profit_col = [c for c in top10.columns if "profit" in c][-1]
    add_bar(ws, "Top 10 movies by profit (USD)",
            list(top10.columns).index(profit_col) + 1, 1, end,
            f"A{end + 2}", money=True)

    ws = wb.create_sheet("Rating Bands")
    end = write_table(ws, rating_bands)
    ws = wb.create_sheet("Budget Bands")
    end = write_table(ws, budget_bands)

    ws = wb.create_sheet("Clean Data Sample")
    sample = movies.head(100)
    write_table(ws, sample,
                money_cols=("budget_usd", "revenue_usd", "profit_usd"),
                decimal_cols=("rating", "roi"))

    out = ROOT / "excel" / "movie_analysis_dashboard.xlsx"
    out.parent.mkdir(parents=True, exist_ok=True)
    save_workbook(wb, out)
    print("wrote", out)


def build_dictionary():
    dictionary = pd.read_csv(ROOT / "docs" / "data_dictionary.csv")
    wb = Workbook()
    ws = wb.active
    ws.title = "Data Dictionary"
    ws.sheet_properties.tabColor = "F5C518"
    write_table(ws, dictionary)
    for col, width in zip("ABCDE", (18, 22, 16, 70, 30)):
        ws.column_dimensions[col].width = width
    out = ROOT / "docs" / "data_dictionary.xlsx"
    save_workbook(wb, out)
    print("wrote", out)


if __name__ == "__main__":
    build_dashboard()
    build_dictionary()
