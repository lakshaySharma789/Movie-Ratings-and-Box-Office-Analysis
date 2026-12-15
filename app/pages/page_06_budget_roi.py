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
    page_title("Budget & ROI",
               "Zero/missing budget or revenue is treated as unknown money, never as zero.")
    order = ["Low", "Medium", "High"]
    bands = filtered.groupby("budget_band").agg(
        movies=("movie_id", "count"), avg_profit=("profit_usd", "mean"),
        avg_roi=("roi", "mean"),
        loss_making=("profit_usd", lambda s: int((s < 0).sum()))).reindex(order)
    bar(bands["avg_profit"], "Average profit by budget band (USD)")
    bar(bands["avg_roi"], "Average ROI by budget band")
    st.dataframe(bands.round(2), use_container_width=True)
    st.subheader("Budget vs revenue (both known)")
    pts = filtered.dropna(subset=["budget_usd", "revenue_usd"])[["budget_usd", "revenue_usd"]]
    st.scatter_chart(pts, x="budget_usd", y="revenue_usd")


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
