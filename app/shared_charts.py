"""Chart helpers built on Streamlit's native charts (no extra deps)."""
import streamlit as st

def bar(series, title):
    st.subheader(title)
    if len(series):
        st.bar_chart(series)
    else:
        st.info("No data for the current filters.")

def line(series, title):
    st.subheader(title)
    if len(series):
        st.line_chart(series)
    else:
        st.info("No data for the current filters.")
