"""Page registry and sidebar navigation for the dashboard."""
import streamlit as st
from app.pages import (page_01_executive_overview, page_02_genre_analysis,
                       page_03_yearly_trend, page_04_top_movies_profit,
                       page_05_rating_analysis, page_06_budget_roi,
                       page_07_data_quality, page_08_sql_analytics,
                       page_09_dataset_explorer, page_10_project_info)

PAGES = {
    "Executive Overview": page_01_executive_overview.render,
    "Genre Analysis": page_02_genre_analysis.render,
    "Yearly Box-Office Trend": page_03_yearly_trend.render,
    "Top Movies & Profit": page_04_top_movies_profit.render,
    "Rating Analysis": page_05_rating_analysis.render,
    "Budget & ROI": page_06_budget_roi.render,
    "Data Quality": page_07_data_quality.render,
    "SQL Analytics": page_08_sql_analytics.render,
    "Dataset Explorer": page_09_dataset_explorer.render,
    "Project Info & Downloads": page_10_project_info.render,
}

def select_page():
    return st.sidebar.radio("Page", list(PAGES))

def render_page(name, movies, bridge, filtered):
    PAGES[name](movies, bridge, filtered)
