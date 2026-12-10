"""Tatnall track & field dashboard: state titles and all-time lists.

Reads the SQLite database "Tatnall State Titles.db" that sits next to this file.
Run:  pip install -r requirements.txt   then   streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Tatnall Track & Field", layout="wide")
nav = st.navigation([
    st.Page("titles.py", title="State titles", default=True),
    st.Page("leaderboards.py", title="All-time lists"),
])
nav.run()
