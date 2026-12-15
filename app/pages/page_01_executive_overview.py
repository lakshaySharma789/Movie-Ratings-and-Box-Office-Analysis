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
    page_title("Executive Overview",
               "Synthetic IMDb/TMDB-style data (invented titles/directors, fixed seed) — not real IMDb/TMDB data.")
    known = kpi_row(filtered)
    c1, c2, c3 = st.columns(3)
    c1.metric("Total profit (known)", usd(known["profit_usd"].sum()))
    c2.metric("Median ROI", f"{known['roi'].median():.2f}" if len(known) else "—")
    top = filtered.nlargest(1, "profit_usd")
    c3.metric("Most profitable movie",
              top.iloc[0]["title"] if len(top) else "—",
              usd(top.iloc[0]["profit_usd"]) if len(top) else None)
    bar(filtered.groupby("release_year")["revenue_usd"].sum(),
        "Total revenue by release year (USD)")
    st.subheader("Top 10 movies by profit")
    cols = ["title", "release_year", "primary_genre", "rating", "budget_usd", "revenue_usd", "profit_usd"]
    st.dataframe(filtered.nlargest(10, "profit_usd")[cols], use_container_width=True)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
