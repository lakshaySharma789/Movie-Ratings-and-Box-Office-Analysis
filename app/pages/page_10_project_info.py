import streamlit as st
try:
    from app.components import kpi_row, page_title
    from app.data_loader import genre_view
    from app.shared_charts import bar, line
    from app.theme import usd
except ImportError:
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.components import kpi_row, page_title
    from app.data_loader import genre_view
    from app.shared_charts import bar, line
    from app.theme import usd

def render(movies, bridge, filtered):
    page_title("Project Info & Downloads")
    st.markdown("""
**Movie Ratings and Box-Office Analysis** — B.Tech 2nd-year Data Analytics
project (ABES Project 22, Sports and Entertainment).

- **Tools:** Python (pandas, matplotlib), SQLite locally / Oracle SQL,
  Power BI, Excel, Streamlit.
- **Data:** synthetic dataset modelled on IMDb/TMDB-style fields, fixed
  seed, invented titles and directors. Not real IMDb/TMDB data.
- **Rules:** profit only where budget and revenue are both known (> 0);
  a multi-genre movie counts once at movie level and once per genre at
  genre level; invalid rows are quarantined, never silently dropped.
""")
    from pathlib import Path
    root = Path(__file__).resolve().parents[2]
    for label, rel in [("Cleaned movies (CSV)", "data/clean/movies_clean.csv"),
                       ("KPIs (JSON)", "reports/kpis.json"),
                       ("Final report (Markdown)", "docs/03_Report.md")]:
        path = root / rel
        if path.exists():
            st.download_button(f"Download {label}", path.read_bytes(),
                               file_name=path.name)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
