# Tatnall Track & Field (Streamlit)

A two-page dashboard in black and gold, read live from `Tatnall State Titles.db`:

- **State titles:** 232 individual and 68 relay state championships since 2000.
- **All-time lists:** 20,860 performances and 2,538 relays from the team's results database, 1964–2026.

## Run it on your computer

1. Install Python 3.9 or newer.
2. In this folder, run:

   ```
   pip install -r requirements.txt
   streamlit run app.py
   ```

3. Your browser opens at http://localhost:8501. Switch pages in the sidebar.

## All-time lists page

- **Choices in the sidebar:** girls or boys, and outdoor or indoor.
- **Mile and 2 mile:** every 1500m and 1600m counts toward the mile, and every 3000m and 3200m toward 2 miles. The factors are ×1.0058 from 1600m/3200m and ×1.0729 from 1500m/3000m, stored in the `event_conversions` table. The race actually run is shown next to each converted mark.
- **School records:** the current record in every event.
- **All-time list:** high school (grades 9–12) or any single grade, optionally one graduating class, with a CSV download.
- **Record progression:** each time the record fell, charted over time.
- **Athlete summary:** one athlete's state titles, school records, all-time ranks, personal bests by grade, and relays. Open one directly with `?athlete=<athlete_id>` on the page address.

Hand times rank as if electronic: +0.24s up to 300m and +0.14s from 400m, the conversion the team's results database uses.

## Put it online (free)

1. Put this folder in a GitHub repository, including `Tatnall State Titles.db`.
2. At https://share.streamlit.io, choose "Create app", pick the repository, and set the main file to `app.py`.

## The database

- **Format:** one SQLite file in third normal form, so each athlete, meet, event and season is stored once.
- **Integrity rules:** the database rejects impossible event/season pairs, mismatched relay genders and duplicate titles.
- **Useful views:**
  - `v_all_titles`: every state title, individual and relay.
  - `v_alltime`: the high school all-time list, one mark per athlete.
  - `v_alltime_by_grade`: all-time lists for each grade.
  - `v_record_progression`: each time a record fell.
  - `v_relay_alltime`: relay lists, best per year.
  - `v_performances`: every individual mark.
  - `v_marks`: every mark, plus its Mile / 2 Mile conversion.
