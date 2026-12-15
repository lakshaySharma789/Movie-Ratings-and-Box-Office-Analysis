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
    page_title("Genre Analysis",
               "Genre-level view: a multi-genre movie counts once per genre (bridge table).")
    gv = genre_view(filtered, bridge)
    stats = gv.groupby("genre").agg(movies=("movie_id", "count"),
                                    avg_rating=("rating", "mean"),
                                    total_revenue=("revenue_usd", "sum"),
                                    avg_revenue=("revenue_usd", "mean")).round(2)
    bar(stats["avg_rating"].sort_values(ascending=False), "Average rating by genre")
    bar(stats["total_revenue"].sort_values(ascending=False), "Total revenue by genre (USD)")
    st.dataframe(stats.sort_values("avg_rating", ascending=False), use_container_width=True)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
