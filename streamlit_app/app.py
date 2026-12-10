"""Tatnall track & field: the record board and the state titles, in one touch-friendly app.

Reads the SQLite database "Tatnall State Titles.db" and "board.html" that sit next to this file.
Run:  pip install -r requirements.txt   then   streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="Tatnall Track & Field", layout="wide", initial_sidebar_state="collapsed")

# Black and gold, sized for fingers: every control is at least 56px tall and text is large enough to read on a wall screen.
st.markdown("""
<style>
html, body, [data-testid="stAppViewContainer"] { font-size: 18px; }
[data-testid="stMainBlockContainer"], .block-container { padding-top: 4.2rem; padding-left: 1.2rem; padding-right: 1.2rem; max-width: 100%; }
h1 { color: #f0cf6a !important; letter-spacing: .01em; }
h2, h3 { color: #f3ecd8 !important; }
/* top navigation */
[data-testid="stHeader"] { background: #0b0b0a; border-bottom: 2px solid #d4af37; height: 4rem; }
[data-testid="stHeader"] a, [data-testid="stTopNavLink"] { font-size: 1.15rem !important; font-weight: 700; min-height: 48px; padding: 0 1.1rem !important; display: flex; align-items: center; }
/* buttons, pills, segmented controls */
.stButton button, .stDownloadButton button, [data-testid="stBaseButton-secondary"], [data-testid="stBaseButton-primary"],
[data-testid^="stBaseButton-pills"], [data-testid^="stBaseButton-segmented"] {
  min-height: 56px; font-size: 1.1rem !important; font-weight: 700; border-radius: 12px; padding: 0 1.3rem; border: 2px solid #d4af37; }
[data-testid^="stBaseButton-pills"] p, [data-testid^="stBaseButton-segmented"] p, .stButton button p { font-size: 1.1rem !important; }
[data-testid="stBaseButton-pillsActive"], [data-testid="stBaseButton-segmented_controlActive"] { background: #d4af37 !important; color: #0b0b0a !important; }
[data-testid="stBaseButton-pillsActive"] p, [data-testid="stBaseButton-segmented_controlActive"] p { color: #0b0b0a !important; }
[data-testid="stButtonGroup"] button, [data-testid="stPills"] button, [data-testid="stSegmentedControl"] button { min-height: 56px; padding: 0 1.3rem; border-radius: 12px; }
[data-testid="stButtonGroup"] button p, [data-testid="stButtonGroup"] button div { font-size: 1.1rem !important; font-weight: 700; }
[data-testid="stHeader"] a span, [data-testid="stHeader"] a p { font-size: 1.15rem !important; font-weight: 700; }
/* tabs */
.stTabs [data-baseweb="tab-list"] { gap: 8px; flex-wrap: wrap; }
.stTabs [data-baseweb="tab"] { min-height: 56px; padding: 0 1.2rem; border: 2px solid #3a3424; border-radius: 12px; background: #17150f; }
.stTabs [data-baseweb="tab"] p { font-size: 1.1rem; font-weight: 700; }
.stTabs [aria-selected="true"] { background: #d4af37; border-color: #d4af37; }
.stTabs [aria-selected="true"] p { color: #0b0b0a; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
/* selects, sliders, inputs */
[data-baseweb="select"] > div { min-height: 56px; font-size: 1.1rem; border-radius: 12px; }
[data-baseweb="popover"] li { min-height: 52px; font-size: 1.1rem; }
.stSlider [role="slider"] { width: 30px; height: 30px; }
.stSlider { padding: 0 14px; }
textarea, input { font-size: 1.05rem !important; }
label p, [data-testid="stWidgetLabel"] p { font-size: 1.05rem !important; font-weight: 600; }
/* numbers and tables */
[data-testid="stMetricValue"] { color: #f0cf6a; font-size: 2.6rem; font-weight: 800; }
[data-testid="stMetric"] { background: #17150f; border: 1px solid #3a3424; border-radius: 14px; padding: 14px 18px; }
[data-testid="stDataFrame"] { font-size: 1.05rem; }
iframe { border: 0; }

/* page switcher */
.st-key-pagebar { gap: 10px; padding: 0 12px; flex-wrap: nowrap; }
.st-key-pagebar a { min-height: 54px; padding: 0 1.2rem; border: 2px solid #d4af37; border-radius: 12px; background: #17150f;
  display: flex; align-items: center; justify-content: center; text-decoration: none; }
.st-key-pagebar a p { font-size: 1.15rem !important; font-weight: 800; color: #f3ecd8; white-space: nowrap; }
.st-key-pagebar a[aria-current="page"], .st-key-pagebar a[class*="active"] { background: #d4af37; }
.st-key-pagebar a[aria-current="page"] p { color: #0b0b0a; }
[data-testid="stHeader"] { display: none; }
[data-testid="stMainBlockContainer"], .block-container { padding-top: 1rem !important; }
/* desktop shows the view buttons on the right; phones get a drop-down at the top instead */
.st-key-view_mobile { display: none; }
@media (max-width: 760px) {
  html, body, [data-testid="stAppViewContainer"] { font-size: 16px; }
  h1 { font-size: 1.7rem !important; line-height: 1.15 !important; }
  [data-testid="stMainBlockContainer"], .block-container { padding-left: .7rem !important; padding-right: .7rem !important; }
  .st-key-view_rail { display: none; }
  .st-key-view_mobile { display: block; }
  [data-testid="stButtonGroup"] { flex-wrap: wrap; }
  [data-testid="stButtonGroup"] button { min-height: 48px; padding: 0 .9rem; }
  [data-testid="stMetricValue"] { font-size: 1.9rem; }
  .st-key-pagebar a { flex: 1 1 0; padding: 0 .5rem; min-height: 50px; }
}
</style>
""", unsafe_allow_html=True)

pages = [
    st.Page("board.py", title="Record board", default=True),
    st.Page("titles.py", title="State titles"),
]
nav = st.navigation(pages, position="hidden")
# Our own page switcher, always visible. (Streamlit's built-in top menu collapses into a hidden side drawer on phones.)
with st.container(horizontal=True, key="pagebar"):
    for pg in pages:
        st.page_link(pg, label=pg.title)
nav.run()
