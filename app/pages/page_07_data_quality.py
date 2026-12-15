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
    page_title("Data Quality",
               "Every cleaning rule and the rows it affected — nothing is silently dropped.")
    try:
        from app.data_loader import load_quality_log
    except ImportError:
        from data_loader import load_quality_log
    log = load_quality_log()
    st.dataframe(log, use_container_width=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Clean movies", f"{len(movies):,}")
    c2.metric("Movie-genre rows", f"{len(bridge):,}")
    c3.metric("Unknown profit", f"{int(movies['profit_usd'].isna().sum()):,}")
    st.caption("Invalid-rating rows are quarantined in data/clean/movies_quarantine.csv "
               "and copied to data/rejected/ with the reason recorded.")


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
