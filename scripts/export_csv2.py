import sqlite3, csv, zipfile, os
db = sqlite3.connect('out/Tatnall State Titles.db')
SEASON_ORDER = "CASE season WHEN 'XC' THEN 1 WHEN 'Indoor' THEN 2 ELSE 3 END"
leg = lambda n: f"(SELECT a.athlete FROM relay_legs l JOIN v_athletes a ON a.athlete_id = l.athlete_id WHERE l.relay_title_id = r.relay_title_id AND l.leg = {n})"
exports = {
  'Tatnall State Titles - All Titles.csv':
    f"""SELECT title_type AS "Title Type", year_won AS "Year Won", season AS "Season", gender AS "Gender", event AS "Event",
       event_category AS "Event Category", athlete_or_team AS "Athlete or Relay Team", graduation_year AS "Graduation Year"
       FROM v_all_titles ORDER BY year_won, {SEASON_ORDER}, title_type, event, gender, athlete_or_team""",
  'Tatnall State Titles - Individual Titles.csv':
    f"""SELECT graduation_year AS "Graduation Year", athlete AS "Athlete", gender AS "Gender", event AS "Event",
       event_category AS "Event Category", season AS "Season", year_won AS "Year Won" FROM v_championships
       ORDER BY graduation_year, athlete, year_won, {SEASON_ORDER}, event""",
  'Tatnall State Titles - Relay Titles.csv':
    f"""SELECT r.year_won AS "Year Won", s.code AS "Season", r.gender AS "Gender", e.name AS "Event",
       {leg(1)} AS "Leg 1", {leg(2)} AS "Leg 2", {leg(3)} AS "Leg 3", {leg(4)} AS "Leg 4", r.mark AS "Mark", r.note AS "Note"
       FROM relay_titles r JOIN seasons s USING(season_id) JOIN events e USING(event_id)
       ORDER BY r.year_won, s.sort_order, e.name, r.gender""",
  'Tatnall State Titles - Athlete Totals.csv':
    """SELECT athlete AS "Athlete", gender AS "Gender", grad_year AS "Graduation Year", xc_titles AS "XC Titles",
       indoor_titles AS "Indoor Titles", outdoor_titles AS "Outdoor Titles", individual_titles AS "Individual Titles",
       relay_titles AS "Relay Titles", total_titles AS "Total Titles"
       FROM v_athlete_totals WHERE total_titles > 0 ORDER BY total_titles DESC, individual_titles DESC, grad_year, athlete""",
}
exports.update({
  'Track - All-time Lists.csv':
    """SELECT gender AS "Gender", season AS "Season", event AS "Event", rank AS "Rank", athlete AS "Athlete",
       grad_year AS "Class", grade AS "Grade", mark_display AS "Mark", converted_from AS "Converted From",
       year AS "Year", meet AS "Meet", meet_date AS "Date" FROM v_alltime
       ORDER BY gender, season, event, rank""",
  'Track - All-time Lists by Grade.csv':
    """SELECT gender AS "Gender", season AS "Season", event AS "Event", grade AS "Grade", rank AS "Rank", athlete AS "Athlete",
       grad_year AS "Class", mark_display AS "Mark", converted_from AS "Converted From", year AS "Year", meet AS "Meet"
       FROM v_alltime_by_grade ORDER BY gender, season, event, grade, rank""",
  'Track - Record Progressions.csv':
    """SELECT gender AS "Gender", season AS "Season", event AS "Event", meet_date AS "Date", athlete AS "Athlete",
       grade AS "Grade", mark_display AS "Mark", converted_from AS "Converted From", meet AS "Meet"
       FROM v_record_progression ORDER BY gender, season, event, meet_date""",
  'Track - Relay All-time Lists.csv':
    """SELECT gender AS "Gender", season AS "Season", event AS "Event", rank AS "Rank", mark_display AS "Mark",
       runners AS "Runners", year AS "Year", meet AS "Meet" FROM v_relay_alltime ORDER BY gender, season, event, rank""",
  'Track - National Honors.csv':
    """SELECT honor AS "Honor", place AS "Place", division AS "Division", year AS "Year", meet AS "Meet", gender AS "Gender",
       event AS "Event", mark_display AS "Mark", honoree AS "Athlete or Relay", source AS "Source" FROM v_national_honors ORDER BY meet_date""",
  'Track - Delaware Records.csv':
    """SELECT honor AS "Honor", season AS "Season", gender AS "Gender", event AS "Event", COALESCE(official_mark, mark_display) AS "Mark",
       year AS "Year", meet AS "Meet", holder AS "Athlete or Relay", as_of AS "Note", source AS "Source" FROM v_state_honors ORDER BY honor, meet_date""",
  'Track - Every Performance.csv':
    """SELECT meet_date AS "Date", meet AS "Meet", season AS "Season", gender AS "Gender", event AS "Event",
       athlete AS "Athlete", grad_year AS "Class", grade AS "Grade", mark_display AS "Mark",
       CASE relay_split WHEN 1 THEN 'relay split' END AS "Note", comments AS "Comments"
       FROM v_performances ORDER BY meet_date, event, gender, rank_mark""",
})
TABLES = ['seasons','event_categories','events','event_seasons','athletes','championships','relay_titles','relay_legs',
          'meets','event_conversions','performances','performance_conversions','relay_performances','relay_performance_legs','national_honors','state_honors']
for t in TABLES:
    exports[f'{t}.csv'] = f"SELECT * FROM {t} ORDER BY rowid"
counts = {}
for name, sql in exports.items():
    cur = db.execute(sql); rows = cur.fetchall()
    with open(os.path.join('csv', name), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow([d[0] for d in cur.description]); w.writerows(rows)
    counts[name] = len(rows)
with zipfile.ZipFile('csv/Tatnall State Titles CSVs.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for name in exports:
        z.write(os.path.join('csv', name), name)
for k, v in counts.items():
    print(f"{v:4d}  {k}")
