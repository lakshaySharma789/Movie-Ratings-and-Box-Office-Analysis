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
    page_title("Top Movies & Profit",
               "Profit = revenue - budget, only where both are known (> 0).")
    top = filtered.nlargest(10, "profit_usd")
    bar(top.set_index("title")["profit_usd"], "Top 10 movies by profit (USD)")
    cols = ["title", "release_year", "primary_genre", "rating", "votes",
            "budget_usd", "revenue_usd", "profit_usd", "roi"]
    st.dataframe(top[cols], use_container_width=True)
    st.subheader("Loss-making movies (known profit below zero)")
    losses = filtered[filtered["profit_usd"] < 0].nsmallest(10, "profit_usd")
    st.dataframe(losses[cols], use_container_width=True)


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
