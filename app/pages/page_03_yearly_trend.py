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
    page_title("Yearly Box-Office Trend")
    yearly = filtered.groupby("release_year").agg(
        movies=("movie_id", "count"), avg_rating=("rating", "mean"),
        total_revenue=("revenue_usd", "sum"), total_profit=("profit_usd", "sum"))
    line(yearly["total_revenue"], "Total revenue by release year (USD)")
    line(yearly["avg_rating"], "Average rating by release year")
    bar(yearly["movies"], "Movies per release year")
    st.dataframe(yearly.round(2), use_container_width=True)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
