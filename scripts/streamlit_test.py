"""Run every page of the Streamlit app headlessly and fail on any exception or a 'nan' shown to the user."""
import sys
from streamlit.testing.v1 import AppTest
ok = True
for page in ("board.py", "titles.py", "leaderboards.py"):
    at = AppTest.from_file(f"../streamlit_app/{page}", default_timeout=120).run()
    text = " ".join(str(getattr(e, "value", "")) for e in at.main)
    frames = " ".join(df.value.astype(str).to_string() for df in at.dataframe)
    bad = [e.value for e in at.exception] + (["'from nan' shown"] if "from nan" in text + frames else [])
    print(page, "OK" if not bad else bad, "| titles:", [t.value for t in at.title][:1], "| tables:", len(at.dataframe))
    ok &= not bad
at = AppTest.from_file("../streamlit_app/titles.py", default_timeout=120).run()
for name in ["Most titles", "By year", "By event", "Athlete heat sheet", "Relay titles", "Data & export", "SQL", "Top 5 by event"]:
    at.button(key=f"view_{name}").click().run()
    bad = [e.value for e in at.exception]
    print("titles view:", name, "OK" if not bad else bad, "| tables:", len(at.dataframe), "| markdown:", sum("t5grid" in m.value for m in at.markdown))
    ok &= not bad
sys.exit(0 if ok else 1)
