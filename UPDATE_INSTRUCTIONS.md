# Daily update: Tatnall records from MileSplit

This folder rebuilds the Tatnall track & field records database (state titles + every track result) and its outputs:

| Output | Where it is published |
|---|---|
| `lb/index.html`, `lb/leaderboards.json`, `lb/logo.png` | Leaderboard kiosk artifact, slug `6a99c034-6890-4481-ba1a-f67420bf2c56` (owner-only) |
| `site/index.html`, `site/logo.png` | State champions page artifact, slug `4aec44c6-2460-433a-98b6-807e46859cb3` (**public**) |
| `streamlit_app/` (with the rebuilt `.db` and `board.html`, the kiosk embedded as the Record board page) | Streamlit app, if deployed from this repo (`streamlit_app/app.py`) — it redeploys on push |
| `out/`, `csv/` | Database, SQL dump, CSVs — committed to the repo |

New results come from MileSplit and are kept in `data/milesplit_results.json`. Never edit or remove earlier entries there;
only append. `scripts/milesplit_import.py` merges them at build time and skips anything already in the database.

## Steps for each run

1. **Clone** `mjw31/TrackRecords` (branch `main`) and work in the repo root.

2. **Find new meets.** WebFetch `https://de.milesplit.com/results` (and, during the outdoor/indoor season, page 2 if listed).
   Collect every meet dated in the current school year (Aug 1 onward) whose ID is not already a key in
   `data/milesplit_results.json` → `meets`. Also include any meet in `meets` whose `checked` date is within 10 days of the
   meet date (results are often posted late) — re-check those.
   **Start with Tatnall's own team page:** WebFetch `https://de.milesplit.com/teams/5942-tatnall/results`. Its meet list is
   drawn by a script and usually comes back as "Loading Schedule..." (MileSplit's data API is closed to automated readers —
   do not try to get around that). If the list does come back, use it as the list of meets to check. Either way the page
   shows recent articles such as "Entries Breakdown: <meet name>" — every meet named there is one Tatnall entered, so find
   it on the state lists below and check it.
   **Out-of-state meets are not on the Delaware list** (a Dec 2026 Armory meet was missed this way). Every run, also
   WebFetch `https://<st>.milesplit.com/results?year=<YYYY>&month=<M>` for `ny`, `pa`, `nj` and `md` (current month, and
   the previous month during the first 10 days). On those lists, try `/teams/5942` for any meet not yet in `meets` that is
   at The Armory (New York), is a national meet, or whose name resembles a meet Tatnall has attended before — run
   `sqlite3 "out/Tatnall State Titles.db" "SELECT DISTINCT name FROM meets WHERE meet_date >= '2022-01-01'"` to see those
   names (e.g. Coaches Hall of Fame, Hispanic Games, Ursinus, Henderson, Unionville, Penn Relays, Ocean Breeze).
   A team page that says "No performances found" just means Tatnall was not there: record the meet as checked.
   Tatnall also races outside Delaware (Penn Relays, nationals as **"Adrenaline TC"**, PA/MD invitationals): if a
   search for "Tatnall milesplit" or "Adrenaline TC milesplit" shows a recent meet on another state's MileSplit, include it.

3. **Get Tatnall's results for each meet.** WebFetch `https://<state>.milesplit.com/meets/<id>-<slug>/teams/5942`
   (the meet URL plus `/teams/5942`; 5942 is Tatnall's team ID). Cross country meets: record the meet in `meets` with
   `"season": "xc"` and add no results (the database covers track only).
   If the page shows no results yet, record the meet with `"checked"` set to today and no results, so it is re-checked.

4. **Append results** to `data/milesplit_results.json`:
   - `meets["<id>"] = {"name", "date": "YYYY-MM-DD", "season": "indoor"|"outdoor"|"xc", "url", "checked": "<today>"}`
     (indoor = Dec–Mar meets held indoors; outdoor = Mar–Jun).
   - Each individual result → `results`: `{"meet_id", "date", "meet", "season", "gender": "Boys"|"Girls", "first", "last",
     "grade": 9-12 or 7/8 (null if not shown), "event": as MileSplit names it (e.g. "1600 Meter Run"), "mark": as shown
     ("4:32.10", "18-04.50", "6.9h" for hand times), "place", "round" (Prelims/Finals), "division" (Championship/Seeded/etc.)}`.
   - Each relay → `relays`: same fields minus athlete fields, plus `"runners": [full names in leg order]` (empty list when
     MileSplit shows only "Relay Team").
   - Skip DNF/DNS/DQ/NH/FOUL/NM rows, splits, and MileSplit's automatic conversions (a duplicated row showing the same
     race converted to another distance, e.g. 1500 shown again as a mile, or 55m shown as 60m) — keep only the race as run.
   - When re-checking a meet, do not add a result that is already in the file for that meet.
   - Never record results of athletes from other teams.

5. **Build and test:**
   ```bash
   bash build.sh                       # rebuilds everything; prints counts and the MileSplit lines of the build report
   python3 scripts/kiosk_test.py       # needs playwright; must print errors [] and phone scrollW 400
   python3 scripts/click_test2.py
   python3 scripts/streamlit_test.py   # needs streamlit; every line must say OK
   ```
   If a test fails, fix only what the new data broke; if unsure, don't publish — report the failure instead.
   Check `tfx/build_report.txt`: "MileSplit results skipped (ambiguous athlete)" lines need a look — note them in the report.

6. **Publish** (only if results were added and tests passed), with the Artifact tools:
   - Leaderboard: `publish_files`, slug `6a99c034-6890-4481-ba1a-f67420bf2c56`, files `index.html` ← `lb/index.html`,
     `leaderboards.json` ← `lb/leaderboards.json`. Get `base_version` from `get_artifact` first.
   - Champions page: `publish_files`, slug `4aec44c6-2460-433a-98b6-807e46859cb3`, files `index.html` ← `site/index.html`,
     with `shared_live: "public"` and `artifact_title: "Tatnall State Champions"`. This public page holds state champions
     only. Never publish the database, a SQL dump or a SQL console to it — the coach had those taken down.

7. **Commit and push** to `main`: `git add -A && git commit -m "Tatnall records: MileSplit update <date>"`,
   then `git push`.

8. **Report** in 3-5 lines: meets checked, results/relays added, new athletes, any new school records (compare the
   current record for each event before and after), anything skipped and why.

## Rules that must not change
- 300m/500m/600m/1000m are indoor-only events.
- National champion / All-American honors count only Championship-section results (`scripts/national_web.py`).
- Penn Relays champion badges count Championship of America relay wins and individual championship events, not section wins (`PENN_RELAYS_TITLES` in `scripts/national_web.py`).
- State record badges are for **active** Delaware state records only (`scripts/state_web.py`).
- The kiosk is always full screen; there is no full-screen button.
