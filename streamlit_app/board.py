"""Record board page: the touch-screen record wall, embedded whole (school records, all-time lists, record history,
athlete summaries). board.html is written by scripts/export_board.py from lb/index.html and lb/leaderboards.json."""
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.markdown("""<style>
[data-testid="stMainBlockContainer"], .block-container { padding: 4rem 0 0 0 !important; }
iframe { width: 100%; height: calc(100vh - 4.2rem) !important; display: block; }
</style>""", unsafe_allow_html=True)


@st.cache_data
def board_html(mtime: float) -> str:
    return (Path(__file__).with_name("board.html")).read_text(encoding="utf-8")


path = Path(__file__).with_name("board.html")
components.html(board_html(path.stat().st_mtime), height=900, scrolling=True)
