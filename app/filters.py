"""Sidebar filters shared by all pages: genre, year range, rating."""
import streamlit as st

def apply_filters(movies, bridge):
    st.sidebar.header("Filters")
    genres = sorted(bridge["genre"].unique())
    selected = st.sidebar.multiselect("Genre", genres, default=genres)
    lo, hi = int(movies["release_year"].min()), int(movies["release_year"].max())
    years = st.sidebar.slider("Release year", lo, hi, (lo, hi))
    min_rating = st.sidebar.slider("Minimum rating", 0.0, 10.0, 0.0, step=0.5)
    ids = bridge.loc[bridge["genre"].isin(selected), "movie_id"].unique()
    filtered = movies[
        movies["movie_id"].isin(ids)
        & movies["release_year"].between(years[0], years[1])
        & (movies["rating"] >= min_rating)
    ].copy()
    st.sidebar.caption(f"{len(filtered):,} of {len(movies):,} movies shown. "
                       "A multi-genre movie is counted once here.")
    return filtered
