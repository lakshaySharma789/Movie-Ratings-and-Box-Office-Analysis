"""Load cleaned movie data (cached) for every dashboard page."""
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]

@st.cache_data
def load_movies():
    return pd.read_csv(ROOT / "data" / "clean" / "movies_clean.csv")

@st.cache_data
def load_bridge():
    return pd.read_csv(ROOT / "data" / "clean" / "movie_genres.csv")

@st.cache_data
def load_quality_log():
    return pd.read_csv(ROOT / "reports" / "data_quality_log.csv")

def genre_view(movies, bridge):
    """One row per movie-genre pair (genre-level analysis only)."""
    return bridge.merge(movies, on="movie_id", how="inner")
