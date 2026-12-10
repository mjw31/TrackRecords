"""Run app.py end to end with stand-ins for streamlit and altair, under several filter settings."""
import sys, types, runpy
from unittest.mock import MagicMock

class Stop(Exception): pass

def make_st(choices):
    st = MagicMock(name="st")
    st.cache_data = lambda f=None, **k: f if f else (lambda g: g)
    st.stop.side_effect = Stop
    st.session_state = {}
    st.query_params = choices.pop("_qp", {})
    log = []
    def radio(label, options, index=0, **k): return choices.get(label, options[index])
    def multiselect(label, options, default=None, **k): return choices.get(label, default if default is not None else [])
    def slider(label, mn=None, mx=None, value=None, **k):
        assert mn is None or mx is None or mn < mx, f"slider {label}: min {mn} !< max {mx}"
        return choices.get(label, value)
    def selectbox(label, options, index=0, format_func=str, **k):
        options = list(options); v = choices.get(label, options[index] if options else None)
        if v is None and options: v = options[min(len(options)-1, 5)]
        if options: [format_func(o) for o in options]
        return v
    def text_area(label, value="", **k): return choices.get(label, value)
    def select_slider(label, options=(), value=None, **k): return choices.get(label, value)
    def button(label, **k): return choices.get(label, False)
    def tabs(names): return [MagicMock(name=n) for n in names]
    def columns(n, **k):
        cols = []
        for i in range(n if isinstance(n, int) else len(n)):
            c = MagicMock(name=f"col{i}")
            c.selectbox.side_effect = selectbox; c.select_slider.side_effect = select_slider; c.radio.side_effect = radio
            cols.append(c)
        return cols
    def capture(kind):
        def f(*a, **k):
            log.append((kind, a, k)); return MagicMock()
        return f
    st.radio.side_effect = radio; st.multiselect.side_effect = multiselect; st.slider.side_effect = slider
    st.select_slider.side_effect = select_slider; st.selectbox.side_effect = selectbox; st.text_area.side_effect = text_area; st.button.side_effect = button
    st.tabs.side_effect = tabs; st.columns.side_effect = columns
    for k in ["title", "subheader", "metric", "dataframe", "info", "error", "caption", "download_button", "altair_chart"]:
        getattr(st, k).side_effect = capture(k)
    st.sidebar.__enter__ = lambda self: st; st.sidebar.__exit__ = lambda *a: False
    return st, log

import sys as _sys
PAGE = _sys.argv[1] if len(_sys.argv) > 1 else "titles"
if PAGE == "leaderboards":
    cases = {
      "default": {},
      "boys indoor": {"Team": "Boys", "Season": "Indoor"},
      "mile": {"Event": "Mile", "Team": "Boys"},
      "relay": {"Event": "4x800m Relay"},
      "freshmen class": {"List": "Freshmen", "Class of": 2016, "Event": "800m", "Team": "Boys"},
      "all list": {"Show": "All", "Event": "Shot Put", "Team": "Boys"},
      "field progression": {"Event": "Long Jump"},
      "athlete": {"Athlete": None},
      "napoleon deep link": {"Team": "Boys", "_qp": {"athlete": "46"}},
      "napoleon": {"Team": "Boys", "Athlete": 46},
    }
else:
    cases = {
      "default": {},
      "individual girls outdoor": {"Titles": "Individual", "Boys / girls": ["Girls"], "Season": ["Outdoor"]},
      "relays only": {"Titles": "Relays"},
      "relays XC (empty)": {"Titles": "Relays", "Season": ["XC"]},
      "boys 2015-2019": {"Boys / girls": ["Boys"], "Years won": (2015, 2019)},
      "one year, few athletes": {"Years won": (2001, 2001)},
      "sql run": {"Run query": True},
      "sql bad": {"Run query": True, "SQL": "SELEC nonsense"},
      "sql write blocked": {"Run query": True, "SQL": "DELETE FROM championships"},
    }
for name, ch in cases.items():
    st, log = make_st(ch)
    sys.modules["streamlit"] = st; sys.modules["altair"] = MagicMock(name="alt")
    try:
        runpy.run_path(f"./streamlit_app/{PAGE}.py", run_name="__main__")
        ended = "ran to end"
    except Stop:
        ended = "stopped (st.stop)"
    titles = [a[0] for k, a, kw in log if k == "title"]
    subs = [a[0] for k, a, kw in log if k == "subheader"]
    mets = [(a[0], a[1]) for k, a, kw in log if k == "metric"][:4]
    errs = [a[0] for k, a, kw in log if k in ("error", "info")]
    dfs = [len(a[0]) for k, a, kw in log if k == "dataframe"]
    print(f"[{name}] {ended} | {titles} | {mets} | subs={subs} | df rows={dfs} | msgs={errs}")
