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
    page_title("Dataset Explorer")
    search = st.text_input("Search title or director")
    view = filtered
    if search:
        mask = (view["title"].str.contains(search, case=False, na=False)
                | view["director"].str.contains(search, case=False, na=False))
        view = view[mask]
    st.caption(f"{len(view):,} movies match the filters and search.")
    st.dataframe(view, use_container_width=True)
    st.download_button("Download filtered movies (CSV)",
                       view.to_csv(index=False).encode("utf-8"),
                       file_name="movies_filtered.csv", mime="text/csv")


if __name__ == "__main__":
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    from app.data_loader import load_bridge, load_movies
    from app.filters import apply_filters
    _movies, _bridge = load_movies(), load_bridge()
    render(_movies, _bridge, apply_filters(_movies, _bridge))
