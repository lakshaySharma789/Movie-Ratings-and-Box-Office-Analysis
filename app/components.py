"""Reusable KPI cards and headings."""
import streamlit as st
try:
    from app.theme import usd
except ImportError:  # running inside app/ as script dir
    from theme import usd

def page_title(title, subtitle=None):
    st.title(title)
    if subtitle:
        st.caption(subtitle)

def kpi_row(movies):
    known = movies.dropna(subset=["profit_usd"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Movies", f"{len(movies):,}")
    c2.metric("Average rating", f"{movies['rating'].mean():.2f}" if len(movies) else "—")
    c3.metric("Total revenue", usd(movies["revenue_usd"].sum()))
    c4.metric("% profitable (known profit)",
              f"{100 * (known['profit_usd'] > 0).mean():.1f}%" if len(known) else "—")
    return known
