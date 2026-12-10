#!/usr/bin/env bash
# Rebuild the Tatnall records database and every output from the sources in this folder.
# Run from anywhere: bash build.sh
set -euo pipefail
cd "$(dirname "$0")"
DB="Tatnall State Titles"
python3 scripts/build_db_v2.py explode.json "out2/$DB.db" "out2/$DB.sql" > out2/build_log.txt
python3 scripts/clean_tfx.py > tfx/clean_report.txt
python3 scripts/build_track.py "out2/$DB.db" "out/$DB.db" "out/$DB.sql" > tfx/build_report.txt
python3 scripts/export_lb.py "out/$DB.db" lb/leaderboards.json
python3 scripts/export_page_data.py
python3 scripts/export_csv2.py
cp "out/$DB.sql" site/titles.sql.txt
cp "out/$DB.db" streamlit_app/
python3 scripts/export_board.py
rm -f "out/Tatnall Streamlit Dashboard.zip"
(cd streamlit_app && zip -qr "../out/Tatnall Streamlit Dashboard.zip" . -x '__pycache__/*')
python3 - <<'PY'
import sqlite3
c = sqlite3.connect("out/Tatnall State Titles.db")
assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
assert not c.execute("PRAGMA foreign_key_check").fetchall()
print("performances", c.execute("SELECT COUNT(*) FROM performances").fetchone()[0],
      "| relays", c.execute("SELECT COUNT(*) FROM relay_performances").fetchone()[0],
      "| meets", c.execute("SELECT COUNT(*) FROM meets").fetchone()[0],
      "| titles", c.execute("SELECT COUNT(*) FROM championships").fetchone()[0])
PY
grep -i milesplit tfx/build_report.txt || true
