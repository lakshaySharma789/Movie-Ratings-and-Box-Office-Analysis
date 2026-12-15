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
    page_title("SQL Analytics",
               "Results of the star-schema queries in sql/queries.sql (SQLite locally, Oracle scripts in sql/oracle/).")
    from pathlib import Path
    import pandas as pd
    root = Path(__file__).resolve().parents[2]
    results = sorted((root / "reports" / "query_results").glob("*.csv"))
    if not results:
        st.info("Run python3 src/03_load_and_query.py to generate query results.")
        return
    choice = st.selectbox("Query result", [p.name for p in results])
    st.dataframe(pd.read_csv(root / "reports" / "query_results" / choice),
                 use_container_width=True)
    with st.expander("View sql/queries.sql"):
        st.code((root / "sql" / "queries.sql").read_text(encoding="utf-8"), language="sql")


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
