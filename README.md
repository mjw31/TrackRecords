# TrackRecords

Tatnall School track & field records: state titles plus every track result, all-time lists, record progressions,
national and state honors.

- `bash build.sh` rebuilds the database (`out/Tatnall State Titles.db`) and every output.
- `lb/` is the touch-screen leaderboard kiosk; `site/` is the state champions page; `streamlit_app/` is the Streamlit dashboard
  (main file `streamlit_app/app.py`).
- New results are added weekly from MileSplit — see `UPDATE_INSTRUCTIONS.md`.
