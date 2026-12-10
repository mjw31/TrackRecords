"""Add the track results (tfx/clean.pkl) to the titles database, keeping it in 3NF.

Usage: python3 build_track.py TITLES.db OUT.db OUT.sql
"""
import sqlite3, pickle, shutil, sys, os, difflib, json
from collections import Counter, defaultdict

SRC_DB, OUT_DB, OUT_SQL = sys.argv[1:4]
C = pickle.load(open('tfx/clean.pkl', 'rb'))
indiv, relays = C['indiv'], C['relays']
report = Counter()

# one spelling for the Penn Relays ("The Penn Relays", "PENN RELAYS", "Penn relays" -> "Penn Relays")
import re as _re
for _r in indiv + relays:
    if _r.get('meet') and _re.fullmatch(r'(the\s+)?penn\s+relays(\s+carnival)?', _r['meet'].strip(), _re.I):
        if _r['meet'] != 'Penn Relays': report['Penn Relays meet names standardised'] += 1
        _r['meet'] = 'Penn Relays'

# ---------------- national-meet results found online (athletes often entered as "Adrenaline TC")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as _pd
from national_web import RESULTS as WEB_RESULTS, RELAYS as WEB_RELAYS, NATIONAL_TITLES, ALL_AMERICANS, PENN_RELAYS_TITLES
from state_web import STATE_HONORS
def _inches(m):
    ft, inch = m.split('-'); return int(ft) * 12 + float(inch)
_keys = {}
for r in indiv: _keys.setdefault((r['first'], r['last'], r['gender']), set()).add(r['akey'])
_INDOOR_MEET = lambda meet: 'indoor' in meet.lower()
for i, (d, meet, g, first, last, ev, mark, note, url) in enumerate(WEB_RESULTS):
    ks = _keys.get((first, last, g), set())
    assert len(ks) == 1, (first, last, ks)
    field = isinstance(mark, str)
    val = _inches(mark) if field else float(mark)
    dt = _pd.Timestamp(d)
    dup = any(r['akey'] in ks and r['event'] == ev and r['date'] is not None and abs((r['date'] - dt).days) <= 3 and abs(r["mark"] - val) < 0.005 for r in indiv)
    if dup: report['national-meet results already in the database'] += 1; continue
    ak = next(iter(ks))
    indiv.append(dict(src=-1000 - i, first=first, last=last, gender=g, event=ev, mark=val, units='in' if field else 's', hand=False,
                      indoor=_INDOOR_MEET(meet), date=dt, meet=meet, grade=None, relay_split=False,
                      comments=f"{note} (from published results: {url})", converted=False, conv=None, grad=ak[3], akey=ak))
    report['national-meet results added from published results'] += 1
for i, (d, meet, g, ev, mark, legs, note, url) in enumerate(WEB_RELAYS):
    dt = _pd.Timestamp(d)
    if any(r['gender'] == g and r['event'] == ev and r['date'] is not None and abs((r['date'] - dt).days) <= 3 and abs(r['seconds'] - mark) < 0.011 for r in relays):
        report['national-meet relays already in the database'] += 1; continue
    relays.append(dict(src=-2000 - i, gender=g, event=ev, seconds=float(mark), hand=False, indoor=_INDOOR_MEET(meet), date=dt, meet=meet,
                       legs=list(legs), comments=f"{note} (from published results: {url})"))
    report['national-meet relays added from published results'] += 1

# ---------------- results collected each week from Tatnall's MileSplit meet pages (see UPDATE_INSTRUCTIONS.md)
from milesplit_import import add_milesplit
add_milesplit(indiv, relays, report)

if os.path.exists(OUT_DB): os.remove(OUT_DB)
shutil.copy(SRC_DB, OUT_DB)
con = sqlite3.connect(OUT_DB)
con.execute('PRAGMA foreign_keys = ON')
cur = con.cursor()

TRACK_SCHEMA = """
-- How an event is measured (depends only on the event)
ALTER TABLE events ADD COLUMN measure TEXT NOT NULL DEFAULT 'time' CHECK (measure IN ('time','distance'));
-- Seconds added to a hand time to compare it with an electronic (FAT) time: 0.24 up to 300m, 0.14 from 400m
ALTER TABLE events ADD COLUMN hand_adjust REAL NOT NULL DEFAULT 0.14 CHECK (hand_adjust IN (0, 0.14, 0.24));

-- One row per meet; a meet belongs to one season
CREATE TABLE meets (
    meet_id     INTEGER PRIMARY KEY,
    name        TEXT,
    meet_date   TEXT CHECK (meet_date IS NULL OR meet_date GLOB '[12][0-9][0-9][0-9]-[01][0-9]-[0-3][0-9]'),
    season_id   INTEGER NOT NULL REFERENCES seasons(season_id),
    UNIQUE (name, meet_date, season_id)
);

-- One row per individual track or field performance (seconds for time events, inches for distance events)
CREATE TABLE performances (
    performance_id INTEGER PRIMARY KEY,
    athlete_id     INTEGER NOT NULL REFERENCES athletes(athlete_id),
    event_id       INTEGER NOT NULL REFERENCES events(event_id),
    meet_id        INTEGER NOT NULL REFERENCES meets(meet_id),
    grade_recorded INTEGER CHECK (grade_recorded BETWEEN 5 AND 12),   -- grade as entered; the views derive grade from class year + date
    mark           REAL NOT NULL CHECK (mark > 0),
    hand_timed     INTEGER NOT NULL DEFAULT 0 CHECK (hand_timed IN (0,1)),
    relay_split    INTEGER NOT NULL DEFAULT 0 CHECK (relay_split IN (0,1)),
    converted      INTEGER NOT NULL DEFAULT 0 CHECK (converted IN (0,1)),   -- mark is a converted value whose original race was not recorded
    comments       TEXT
);

-- One row per relay performance; runners as recorded (often surnames or first names only)
CREATE TABLE relay_performances (
    relay_performance_id INTEGER PRIMARY KEY,
    event_id     INTEGER NOT NULL REFERENCES events(event_id),
    meet_id      INTEGER NOT NULL REFERENCES meets(meet_id),
    gender       TEXT NOT NULL CHECK (gender IN ('Boys','Girls')),
    mark         REAL NOT NULL CHECK (mark > 0),
    hand_timed   INTEGER NOT NULL DEFAULT 0 CHECK (hand_timed IN (0,1)),
    comments     TEXT
);
CREATE TABLE relay_performance_legs (
    relay_performance_id INTEGER NOT NULL REFERENCES relay_performances(relay_performance_id) ON DELETE CASCADE,
    leg          INTEGER NOT NULL CHECK (leg BETWEEN 1 AND 4),
    runner       TEXT NOT NULL,                                   -- as written in the results
    athlete_id   INTEGER REFERENCES athletes(athlete_id),         -- linked when the name identifies one athlete
    source       TEXT NOT NULL DEFAULT 'results'                  -- where the runner came from
                 CHECK (source IN ('results', 'published results', 'comments', 'same race entered twice', 'state title record', 'likely lineup')),
    PRIMARY KEY (relay_performance_id, leg)
);
CREATE INDEX idx_relayleg_athlete ON relay_performance_legs(athlete_id);
CREATE TRIGGER trg_relayperf_leg_gender BEFORE INSERT ON relay_performance_legs
WHEN NEW.athlete_id IS NOT NULL AND (SELECT gender FROM athletes WHERE athlete_id = NEW.athlete_id)
  <> (SELECT gender FROM relay_performances WHERE relay_performance_id = NEW.relay_performance_id)
BEGIN SELECT RAISE(ABORT, 'runner gender must match the relay'); END;

-- How races at one distance are converted to another for combined lists (1500/1600m -> Mile, 3000/3200m -> 2 Mile)
CREATE TABLE event_conversions (
    from_event_id INTEGER NOT NULL REFERENCES events(event_id),
    to_event_id   INTEGER NOT NULL REFERENCES events(event_id),
    factor        REAL NOT NULL CHECK (factor > 0),
    PRIMARY KEY (from_event_id),
    CHECK (from_event_id <> to_event_id)
);

-- The results database's converted equivalent of a race (e.g. a 3000m converted to 3200m), kept as recorded
CREATE TABLE performance_conversions (
    performance_id INTEGER PRIMARY KEY REFERENCES performances(performance_id) ON DELETE CASCADE,
    event_id       INTEGER NOT NULL REFERENCES events(event_id),
    mark           REAL NOT NULL CHECK (mark > 0)
);

CREATE INDEX idx_perf_event ON performances(event_id, athlete_id);
CREATE INDEX idx_perf_meet ON performances(meet_id);
CREATE INDEX idx_relayperf_event ON relay_performances(event_id);

-- An event must be contested in the meet's season
CREATE TRIGGER trg_perf_event_season BEFORE INSERT ON performances
WHEN NOT EXISTS (SELECT 1 FROM event_seasons es JOIN meets m ON m.season_id = es.season_id
                 WHERE es.event_id = NEW.event_id AND m.meet_id = NEW.meet_id)
BEGIN SELECT RAISE(ABORT, 'event not contested in this meet''s season'); END;
CREATE TRIGGER trg_perf_not_relay BEFORE INSERT ON performances
WHEN (SELECT ec.name FROM events e JOIN event_categories ec ON ec.category_id = e.category_id WHERE e.event_id = NEW.event_id) = 'Relays'
BEGIN SELECT RAISE(ABORT, 'relay events belong in relay_performances'); END;
CREATE TRIGGER trg_relayperf_is_relay BEFORE INSERT ON relay_performances
WHEN (SELECT ec.name FROM events e JOIN event_categories ec ON ec.category_id = e.category_id WHERE e.event_id = NEW.event_id) <> 'Relays'
BEGIN SELECT RAISE(ABORT, 'relay_performances needs a relay event'); END;
CREATE TRIGGER trg_relayperf_event_season BEFORE INSERT ON relay_performances
WHEN NOT EXISTS (SELECT 1 FROM event_seasons es JOIN meets m ON m.season_id = es.season_id
                 WHERE es.event_id = NEW.event_id AND m.meet_id = NEW.meet_id)
BEGIN SELECT RAISE(ABORT, 'event not contested in this meet''s season'); END;

-- Readable performances, marks formatted the way results are printed
CREATE VIEW v_performances AS
SELECT p.performance_id, a.athlete_id, a.athlete, a.gender, a.grad_year,
       CASE WHEN a.grad_year IS NOT NULL AND m.meet_date IS NOT NULL
            THEN 12 - (a.grad_year - (CAST(substr(m.meet_date, 1, 4) AS INTEGER)
                                      + (CAST(substr(m.meet_date, 6, 2) AS INTEGER) > 7)))
            ELSE p.grade_recorded END AS grade,
       e.name AS event, ec.name AS event_category, e.measure, s.code AS season,
       m.name AS meet, m.meet_date, CAST(substr(m.meet_date, 1, 4) AS INTEGER) AS year,
       p.mark, p.hand_timed, p.relay_split, p.converted,
       CASE WHEN e.measure = 'time' THEN p.mark + p.hand_timed * e.hand_adjust ELSE p.mark END AS rank_mark,
       CASE WHEN e.measure = 'distance'
            THEN printf('%d-%05.2f', CAST(p.mark / 12 AS INTEGER), p.mark - 12 * CAST(p.mark / 12 AS INTEGER))
            WHEN p.mark >= 60 AND p.hand_timed = 1
            THEN printf('%d:%04.1fh', CAST(p.mark / 60 AS INTEGER), p.mark - 60 * CAST(p.mark / 60 AS INTEGER))
            WHEN p.mark >= 60
            THEN printf('%d:%05.2f', CAST(p.mark / 60 AS INTEGER), p.mark - 60 * CAST(p.mark / 60 AS INTEGER))
            WHEN p.hand_timed = 1 THEN printf('%.1fh', p.mark)
            ELSE printf('%.2f', p.mark) END AS mark_display,
       p.comments
FROM performances p
JOIN v_athletes a        ON a.athlete_id = p.athlete_id
JOIN events e            ON e.event_id = p.event_id
JOIN event_categories ec ON ec.category_id = e.category_id
JOIN meets m             ON m.meet_id = p.meet_id
JOIN seasons s           ON s.season_id = m.season_id;

-- Every mark that can appear on a list: each race as run, plus its Mile / 2 Mile conversion where one applies
CREATE VIEW v_marks AS
SELECT performance_id, athlete_id, athlete, gender, grad_year, grade, event, event_category, measure, season,
       meet, meet_date, year, mark, hand_timed, relay_split, converted, rank_mark, mark_display,
       NULL AS converted_from, comments
FROM v_performances
UNION ALL
SELECT vp.performance_id, vp.athlete_id, vp.athlete, vp.gender, vp.grad_year, vp.grade, e.name, ec.name, e.measure,
       vp.season, vp.meet, vp.meet_date, vp.year, round(vp.rank_mark * cv.factor, 2), 0, vp.relay_split, 1,
       round(vp.rank_mark * cv.factor, 2),
       CASE WHEN vp.rank_mark * cv.factor >= 60
            THEN printf('%d:%05.2f', CAST(vp.rank_mark * cv.factor / 60 AS INTEGER),
                        round(vp.rank_mark * cv.factor, 2) - 60 * CAST(vp.rank_mark * cv.factor / 60 AS INTEGER))
            ELSE printf('%.2f', vp.rank_mark * cv.factor) END,
       vp.mark_display || ' ' || vp.event, vp.comments
FROM v_performances vp
JOIN events fe            ON fe.name = vp.event
JOIN event_conversions cv ON cv.from_event_id = fe.event_id
JOIN events e             ON e.event_id = cv.to_event_id
JOIN event_categories ec  ON ec.category_id = e.category_id;

-- Each athlete's best open mark per event, season and grade (relay splits excluded)
CREATE VIEW v_bests_by_grade AS
SELECT * FROM (
  SELECT vm.*, ROW_NUMBER() OVER (PARTITION BY athlete_id, event, season, grade, converted
           ORDER BY CASE WHEN measure = 'time' THEN rank_mark ELSE -rank_mark END, meet_date) AS rn
  FROM v_marks vm WHERE relay_split = 0 AND grade IS NOT NULL) WHERE rn = 1;

-- All-time high school list (grades 9-12): one best per athlete, ranked
CREATE VIEW v_alltime AS
SELECT RANK() OVER (PARTITION BY event, gender, season
         ORDER BY CASE WHEN measure = 'time' THEN rank_mark ELSE -rank_mark END) AS rank, b.*
FROM (SELECT * FROM (
        SELECT vm.*, ROW_NUMBER() OVER (PARTITION BY athlete_id, event, season
                 ORDER BY CASE WHEN measure = 'time' THEN rank_mark ELSE -rank_mark END, meet_date) AS rn
        FROM v_marks vm WHERE relay_split = 0 AND grade BETWEEN 9 AND 12) WHERE rn = 1) b;

-- All-time list for each grade (7th-12th), one mark per athlete
CREATE VIEW v_alltime_by_grade AS
SELECT RANK() OVER (PARTITION BY event, gender, season, grade
         ORDER BY CASE WHEN measure = 'time' THEN rank_mark ELSE -rank_mark END) AS rank, b.*
FROM (SELECT * FROM (SELECT bg.*, ROW_NUMBER() OVER (PARTITION BY athlete_id, event, season, grade
                       ORDER BY CASE WHEN measure = 'time' THEN rank_mark ELSE -rank_mark END) AS rn2
                     FROM v_bests_by_grade bg) WHERE rn2 = 1) b;

-- School-record progression: each dated high school mark that beat every earlier mark (converted marks included)
CREATE VIEW v_record_progression AS
SELECT * FROM (
  SELECT vm.*,
         MIN(rank_mark) OVER w AS prev_best_time, MAX(rank_mark) OVER w AS prev_best_distance
  FROM v_marks vm
  WHERE relay_split = 0 AND grade BETWEEN 9 AND 12 AND meet_date IS NOT NULL
  WINDOW w AS (PARTITION BY event, gender, season ORDER BY meet_date, performance_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING))
WHERE (measure = 'time' AND (prev_best_time IS NULL OR rank_mark < prev_best_time))
   OR (measure = 'distance' AND (prev_best_distance IS NULL OR rank_mark > prev_best_distance));

-- The same progression counting only races as actually run (no converted marks)
CREATE VIEW v_record_progression_actual AS
SELECT * FROM (
  SELECT vm.*,
         MIN(rank_mark) OVER w AS prev_best_time, MAX(rank_mark) OVER w AS prev_best_distance
  FROM v_marks vm
  WHERE relay_split = 0 AND converted = 0 AND grade BETWEEN 9 AND 12 AND meet_date IS NOT NULL
  WINDOW w AS (PARTITION BY event, gender, season ORDER BY meet_date, performance_id
               ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING))
WHERE (measure = 'time' AND (prev_best_time IS NULL OR rank_mark < prev_best_time))
   OR (measure = 'distance' AND (prev_best_distance IS NULL OR rank_mark > prev_best_distance));

CREATE VIEW v_relay_performances AS
SELECT r.relay_performance_id, r.gender, e.name AS event, s.code AS season, m.name AS meet, m.meet_date,
       CAST(substr(m.meet_date, 1, 4) AS INTEGER) AS year, r.mark, r.hand_timed,
       r.mark + r.hand_timed * e.hand_adjust AS rank_mark,
       CASE WHEN r.mark >= 60 AND r.hand_timed = 1
            THEN printf('%d:%04.1fh', CAST(r.mark / 60 AS INTEGER), r.mark - 60 * CAST(r.mark / 60 AS INTEGER))
            WHEN r.mark >= 60 THEN printf('%d:%05.2f', CAST(r.mark / 60 AS INTEGER), r.mark - 60 * CAST(r.mark / 60 AS INTEGER))
            WHEN r.hand_timed = 1 THEN printf('%.1fh', r.mark) ELSE printf('%.2f', r.mark) END AS mark_display,
       (SELECT group_concat(name, ', ') FROM (SELECT COALESCE(a.athlete, l.runner) AS name FROM relay_performance_legs l
         LEFT JOIN v_athletes a ON a.athlete_id = l.athlete_id
         WHERE l.relay_performance_id = r.relay_performance_id ORDER BY leg)) AS runners,
       (SELECT CASE WHEN COUNT(*) = 0 THEN NULL WHEN MIN(source) = MAX(source) THEN MIN(source) ELSE 'mixed' END
          FROM relay_performance_legs l WHERE l.relay_performance_id = r.relay_performance_id) AS runners_source,
       r.comments
FROM relay_performances r
JOIN events e  ON e.event_id = r.event_id
JOIN meets m   ON m.meet_id = r.meet_id
JOIN seasons s ON s.season_id = m.season_id;

-- Relay all-time list: each year's best relay per event, ranked
CREATE VIEW v_relay_alltime AS
SELECT RANK() OVER (PARTITION BY event, gender, season ORDER BY rank_mark) AS rank, b.*
FROM (SELECT * FROM (SELECT v.*, ROW_NUMBER() OVER (PARTITION BY event, gender, season, year ORDER BY rank_mark, meet_date) AS rn
                     FROM v_relay_performances v) WHERE rn = 1) b;
"""
con.executescript(TRACK_SCHEMA)
con.executescript("""
-- National honors at national high school meets (New Balance / Nike Nationals): national champions and
-- All-Americans (top-6 in a championship final). One row per honored race, pointing at either the
-- individual performance or the relay.
CREATE TABLE national_honors (
    national_honor_id    INTEGER PRIMARY KEY,
    performance_id       INTEGER REFERENCES performances(performance_id),
    relay_performance_id INTEGER REFERENCES relay_performances(relay_performance_id),
    honor                TEXT NOT NULL CHECK (honor IN ('National champion', 'All-American', 'Penn Relays champion')),
    place                INTEGER CHECK (place BETWEEN 1 AND 6),
    division             TEXT NOT NULL,
    source               TEXT,
    CHECK ((performance_id IS NULL) <> (relay_performance_id IS NULL)),
    CHECK (honor <> 'National champion' OR place = 1),
    UNIQUE (performance_id), UNIQUE (relay_performance_id)
);
-- Delaware state records (current and former) and Delaware all-time #1 marks, from DIAA record lists and press
CREATE TABLE state_honors (
    state_honor_id       INTEGER PRIMARY KEY,
    performance_id       INTEGER REFERENCES performances(performance_id),
    relay_performance_id INTEGER REFERENCES relay_performances(relay_performance_id),
    honor                TEXT NOT NULL CHECK (honor IN ('State record', 'Former state record', 'Delaware all-time #1')),
    official_mark        TEXT,          -- as published, when it differs from the team database
    as_of                TEXT,
    source               TEXT,
    CHECK ((performance_id IS NULL) <> (relay_performance_id IS NULL))
);
CREATE VIEW v_state_honors AS
SELECT s.state_honor_id, s.honor, v.gender, v.event, v.season, v.meet, v.meet_date, v.year, v.mark_display, s.official_mark,
       v.athlete AS holder, v.athlete_id, NULL AS relay_performance_id, s.as_of, s.source
FROM state_honors s JOIN v_performances v ON v.performance_id = s.performance_id
UNION ALL
SELECT s.state_honor_id, s.honor, r.gender, r.event, r.season, r.meet, r.meet_date, r.year, r.mark_display, s.official_mark,
       r.runners, NULL, r.relay_performance_id, s.as_of, s.source
FROM state_honors s JOIN v_relay_performances r ON r.relay_performance_id = s.relay_performance_id;
CREATE VIEW v_national_honors AS
SELECT n.national_honor_id, n.honor, n.place, n.division, v.gender, v.event, v.season, v.meet, v.meet_date, v.year, v.mark_display,
       v.athlete AS honoree, v.athlete_id, NULL AS relay_performance_id, n.source
FROM national_honors n JOIN v_performances v ON v.performance_id = n.performance_id
UNION ALL
SELECT n.national_honor_id, n.honor, n.place, n.division, r.gender, r.event, r.season, r.meet, r.meet_date, r.year, r.mark_display,
       r.runners, NULL, r.relay_performance_id, n.source
FROM national_honors n JOIN v_relay_performances r ON r.relay_performance_id = n.relay_performance_id;
""")

# ---------------- events and categories
cat_id = dict(cur.execute("SELECT name, category_id FROM event_categories"))
season_id = dict(cur.execute("SELECT code, season_id FROM seasons"))
event_id = dict(cur.execute("SELECT name, event_id FROM events"))
CATEGORY = {'55m': 'Sprints', '60m': 'Sprints', '100m': 'Sprints', '200m': 'Sprints', '300m': 'Sprints', '400m': 'Sprints',
            '500m': 'Sprints', '600m': 'Sprints', '800m': 'Distance', '1000m': 'Distance', '1500m': 'Distance',
            '1600m': 'Distance', 'Mile': 'Distance', '3000m': 'Distance', '3200m': 'Distance', '2 Mile': 'Distance',
            '5000m': 'Distance', '55m Hurdles': 'Hurdles', '60m Hurdles': 'Hurdles', '100m Hurdles': 'Hurdles',
            '110m Hurdles': 'Hurdles', '300m Hurdles': 'Hurdles', '400m Hurdles': 'Hurdles',
            'High Jump': 'Jumps', 'Long Jump': 'Jumps', 'Triple Jump': 'Jumps', 'Pole Vault': 'Jumps',
            'Shot Put': 'Throws', 'Discus': 'Throws', 'Javelin': 'Throws'}
DIST = {'High Jump', 'Long Jump', 'Triple Jump', 'Pole Vault', 'Shot Put', 'Discus', 'Javelin'}
for ev in sorted({p['event'] for p in indiv} | {r['event'] for r in relays}):
    if ev not in event_id:
        cat = 'Relays' if ev.endswith('Relay') else CATEGORY[ev]
        cur.execute("INSERT INTO events(name, category_id, measure) VALUES (?,?,?)", (ev, cat_id[cat], 'distance' if ev in DIST else 'time'))
        event_id[ev] = cur.lastrowid; report['events added'] += 1
cur.execute(f"UPDATE events SET measure = 'distance', hand_adjust = 0 WHERE name IN ({','.join('?' * len(DIST))})", sorted(DIST))
SHORT = ['55m', '60m', '100m', '200m', '300m', '55m Hurdles', '60m Hurdles', '100m Hurdles', '110m Hurdles', '300m Hurdles',
         '4x100m Relay', '4x200m Relay', 'Shuttle Hurdle Relay', 'Swedish Medley Relay']
cur.execute(f"UPDATE events SET hand_adjust = 0.24 WHERE name IN ({','.join('?' * len(SHORT))})", SHORT)
# season pairs: add the pairs the results actually contain
have = set(cur.execute("SELECT event_id, season_id FROM event_seasons"))
for rec in indiv + relays:
    pair = (event_id[rec['event']], season_id['Indoor' if rec['indoor'] else 'Outdoor'])
    if pair not in have:
        cur.execute("INSERT INTO event_seasons VALUES (?,?)", pair); have.add(pair)
        report['event/season pairs added'] += 1

# conversions to Mile / 2 Mile: pure distance ratios (1 mile = 1609.344 m)
for frm, to in [('1500m', 'Mile'), ('1600m', 'Mile'), ('3000m', '2 Mile'), ('3200m', '2 Mile')]:
    dist = {'1500m': 1500, '1600m': 1600, '3000m': 3000, '3200m': 3200}[frm]
    factor = round((1609.344 if to == 'Mile' else 3218.688) / dist, 6)
    cur.execute("INSERT INTO event_conversions VALUES (?,?,?)", (event_id[frm], event_id[to], factor))
# a converted Mile / 2 Mile mark lives in the original race's season, so make sure those pairs exist
for frm_ev, to_ev in [('1500m', 'Mile'), ('1600m', 'Mile'), ('3000m', '2 Mile'), ('3200m', '2 Mile')]:
    for (sid,) in cur.execute("SELECT season_id FROM event_seasons WHERE event_id = ?", (event_id[frm_ev],)).fetchall():
        if (event_id[to_ev], sid) not in have:
            cur.execute("INSERT INTO event_seasons VALUES (?,?)", (event_id[to_ev], sid)); have.add((event_id[to_ev], sid))

# ---------------- athletes: link to existing people, else add
existing = [dict(id=i, first=f, last=l, grad=g, gender=x) for i, f, l, g, x in
            cur.execute("SELECT athlete_id, first_name, last_name, grad_year, gender FROM athletes")]
by_last = defaultdict(list)
for e in existing:
    if e['first']: by_last[(e['last'].lower(), e['gender'])].append(e)
akeys = sorted({p['akey'] for p in indiv}, key=lambda k: (k[1], k[0], k[3] or 0, k[2]))
link_notes, athlete_of = [], {}
for first, last, gender, grad in akeys:
    cands = by_last.get((last.lower(), gender), [])
    exact = [e for e in cands if e['first'].lower() == first.lower() and (e['grad'] is None or grad is None or abs(e['grad'] - grad) <= 1)]
    fuzzy = [e for e in cands if e not in exact and e['grad'] is not None and grad is not None and e['grad'] == grad and
             (e['first'].lower().startswith(first.lower()) or first.lower().startswith(e['first'].lower())
              or difflib.SequenceMatcher(None, e['first'].lower(), first.lower()).ratio() >= 0.8)]
    match = exact or fuzzy
    if len(match) == 1:
        e = match[0]; athlete_of[(first, last, gender, grad)] = e['id']; report['track athletes linked to existing records'] += 1
        if e['first'] != first or e['last'] != last:
            link_notes.append(f"{first} {last} (results) = {e['first']} {e['last']} (titles)")
        if e['grad'] is not None and grad is not None and e['grad'] != grad:
            link_notes.append(f"{e['first']} {e['last']}: titles list class of {e['grad']}, results imply {grad}")
        if grad is not None and e['grad'] != grad:
            cur.execute("UPDATE athletes SET grad_year = ? WHERE athlete_id = ?", (grad, e['id']))
        continue
    cur.execute("INSERT INTO athletes(first_name, last_name, grad_year, gender) VALUES (?,?,?,?)", (first, last, grad, gender))
    athlete_of[(first, last, gender, grad)] = cur.lastrowid; report['new athletes added'] += 1

# ---------------- meets
meet_of = {}
def meet_id_for(rec):
    key = (rec['meet'], rec['date'].strftime('%Y-%m-%d') if rec['date'] is not None else None, 'Indoor' if rec['indoor'] else 'Outdoor')
    if key not in meet_of:
        row = cur.execute("SELECT meet_id FROM meets WHERE name IS ? AND meet_date IS ? AND season_id = ?",
                          (key[0], key[1], season_id[key[2]])).fetchone()
        if row: meet_of[key] = row[0]
        else:
            cur.execute("INSERT INTO meets(name, meet_date, season_id) VALUES (?,?,?)", (key[0], key[1], season_id[key[2]]))
            meet_of[key] = cur.lastrowid
    return meet_of[key]

def grade_from(rec, grad):
    if grad is not None and rec['date'] is not None:
        sye = rec['date'].year if rec['date'].month <= 7 else rec['date'].year + 1
        g = 12 - (grad - sye)
        return g if 5 <= g <= 12 else None
    return rec['grade']

for rec in sorted(indiv, key=lambda r: (r['date'] is None, r['date'] or 0, r['src'])):
    grad = rec['akey'][3]
    cur.execute("INSERT INTO performances(athlete_id, event_id, meet_id, grade_recorded, mark, hand_timed, relay_split, converted, comments) VALUES (?,?,?,?,?,?,?,?,?)",
                (athlete_of[rec['akey']], event_id[rec['event']], meet_id_for(rec), rec['grade'], rec['mark'],
                 int(rec['hand']), int(rec['relay_split']), int(rec['converted']), rec['comments']))
    if rec.get('conv'):
        cur.execute("INSERT INTO performance_conversions VALUES (?,?,?)", (cur.lastrowid, event_id[rec['conv'][0]], rec['conv'][1]))
# ---------------- relay runners -> athletes
people = cur.execute("SELECT athlete_id, first_name, last_name, grad_year, gender FROM athletes").fetchall()
by_last2 = defaultdict(list)
for aid, f, l, gy, g in people:
    by_last2[(l.lower(), g)].append((aid, f or '', gy))
active = set()     # (athlete_id, school year) when they recorded an individual mark
for aid, d in cur.execute("SELECT p.athlete_id, m.meet_date FROM performances p JOIN meets m USING(meet_id) WHERE m.meet_date IS NOT NULL"):
    y, mth = int(d[:4]), int(d[5:7]); active.add((aid, y if mth <= 7 else y + 1))
import re, difflib
at_meet, n_year, cats = set(), defaultdict(int), defaultdict(set)
for aid, mid, d, cat in cur.execute("""SELECT p.athlete_id, p.meet_id, m.meet_date, ec.name FROM performances p JOIN meets m USING(meet_id)
                                       JOIN events e USING(event_id) JOIN event_categories ec USING(category_id)"""):
    at_meet.add((aid, mid)); cats[aid].add(cat)
    if d: y, mth = int(d[:4]), int(d[5:7]); n_year[(aid, y if mth <= 7 else y + 1)] += 1
by_gender = defaultdict(list)
for aid, f, l, gy, g in people:
    by_gender[g].append((aid, (f or '').lower(), l.lower(), gy))
JUNK = {'northern delaware'}
def sim(a, b): return 1.0 if a == b else difflib.SequenceMatcher(None, a, b).ratio()
def parse(name):
    n = re.sub(r"^(and|&)\s+", "", name.strip(), flags=re.I).strip(" .,")
    if n.lower() in JUNK or not n: return None
    w = n.split()
    if len(w) == 1: return ('one', w[0].lower())
    if re.match(r"^[A-Za-z]{1,2}\.$", w[0]) or (len(w[0]) <= 2 and w[0].isalpha() and w[0][0].isupper() and len(w) == 2 and len(w[0]) == 1):
        return ('init', w[0].rstrip('.').lower(), ' '.join(w[1:]).lower())
    return ('full', w[0].lower(), ' '.join(w[1:]).lower(), w[-1].lower(), ' '.join(w[:-1]).lower())
NICK = {'alexis': ['lexi', 'alex', 'lex'], 'joseph': ['joe', 'joey'], 'william': ['will', 'bill', 'billy'], 'robert': ['rob', 'bob', 'bobby'],
        'michael': ['mike'], 'katherine': ['katie', 'kate'], 'elizabeth': ['liz', 'lizz', 'lizzie', 'beth'], 'nicholas': ['nick', 'nic'],
        'christopher': ['chris'], 'benjamin': ['ben'], 'samuel': ['sam'], 'matthew': ['matt'], 'thomas': ['tom'], 'daniel': ['dan'],
        'jonathan': ['jon'], 'stephen': ['steve'], 'steven': ['steve'], 'lauren': ['laura'], 'elena': ['elaina'], 'margaret': ['maggie']}
def first_forms(f):
    forms = {f} | set(NICK.get(f, []))
    for full, nn in NICK.items():
        if f in nn: forms.add(full)
    return forms
def candidates(pn, gender, sye):
    out = []
    for aid, f, l, gy in by_gender[gender]:
        if sye is not None:
            if gy is None or not (gy - 5 <= sye <= gy): continue
            if sye == gy - 5 and not n_year[(aid, sye)]: continue      # 7th graders only if they competed that year
        if pn[0] == 'one':
            w = pn[1]; q = max(sim(l, w) if len(w) > 3 else (1.0 if l == w else 0), 0.95 if f == w else 0,
                               0.88 if len(w) >= 3 and f.startswith(w) else 0)
            ok = q >= 0.82
        elif pn[0] == 'init':
            q = sim(l, pn[2]); ok = q >= 0.82 and any(x.startswith(pn[1]) for x in first_forms(f))
        else:
            def fq(given):
                return max([sim(x, given) for x in first_forms(f)] + [0.95 if f and (f.startswith(given) or given.startswith(f)) else 0,
                           0.95 if given in first_forms(f) else 0])
            q1 = min(sim(l, pn[2]), fq(pn[1]))
            q2 = min(sim(l, pn[3]), fq(pn[4]))
            q = max(q1, q2, 1.0 if l == pn[2] and f and len(pn[1]) <= 2 and f[0] == pn[1][0] else 0)
            ok = q >= 0.78
        if ok: out.append((aid, q))
    return out
ran_relay = defaultdict(int)       # (athlete, event, school year) -> times already linked
def candidates_any(pn, gender, sye):
    out = candidates(pn, gender, sye)
    if out or sye is None or pn[0] == 'full': return out
    # last resort: a champion on file with no class year, exact surname only
    key = pn[1] if pn[0] == 'one' else pn[2]
    return [(aid, 1.0) for aid, f, l, gy in by_gender[gender] if gy is None and l == key
            and (pn[0] == 'one' or (f and f.startswith(pn[1])))]
def choose(cands, ctx):
    if not cands: return None
    ev, mid, sye = ctx
    def score(c):
        aid, q = c
        return (round(q, 2), (aid, mid) in at_meet, ran_relay[(aid, ev, sye)], n_year[(aid, sye)] > 0, n_year[(aid, sye)])
    ranked = sorted(cands, key=score, reverse=True)
    if len(ranked) > 1 and score(ranked[0]) == score(ranked[1]): return None
    return ranked[0][0]
def link_legs(rec, gender, final):
    d = rec['date']; sye = (d.year if d.month <= 7 else d.year + 1) if d is not None else None
    ctx = (rec['event'], meet_id_for(rec), sye); used, out = set(), []
    for name in rec['legs'][:4]:
        pn = parse(name)
        cands = [c for c in candidates_any(pn, gender, sye) if c[0] not in used] if pn else []
        if os.environ.get('DEBUG_NAME') and os.environ['DEBUG_NAME'] == name: print('DEBUG', name, gender, sye, pn, cands, final)
        if final:   # second pass: siblings told apart by who already ran this relay that year
            aid = choose(cands, ctx)
        else:
            aid = cands[0][0] if len(cands) == 1 else None
        if aid: used.add(aid)
        out.append(aid)
    return out

order = sorted(relays, key=lambda r: (r['date'] is None, r['date'] or 0, r['src']))
other = {'Boys': 'Girls', 'Girls': 'Boys'}
# typical mark for each relay/season/team as recorded, to catch relays filed under the wrong team
import math, statistics
_marks = defaultdict(list)
for rec in relays: _marks[(rec['event'], rec['indoor'], rec['gender'])].append(rec['seconds'])
med = {k: statistics.median(v) for k, v in _marks.items() if len(v) >= 5}
def time_signal(rec):
    own, oth = med.get((rec['event'], rec['indoor'], rec['gender'])), med.get((rec['event'], rec['indoor'], other[rec['gender']]))
    if not own or not oth: return 0
    d_own, d_oth = abs(math.log(rec['seconds'] / own)), abs(math.log(rec['seconds'] / oth))
    return 2 if d_oth < d_own * 0.5 else (-2 if d_own < d_oth * 0.5 else 0)
flipped_list = []
# pass 1: unambiguous links only, to learn who ran which relay each season; also settle mis-entered team
for rec in order:
    a = link_legs(rec, rec['gender'], False); b = link_legs(rec, other[rec['gender']], False)
    mid = meet_id_for(rec)
    na, nb = sum(x is not None for x in a), sum(x is not None for x in b)
    wa = sum(1 + ((x, mid) in at_meet) for x in a if x); wb = sum(1 + ((x, mid) in at_meet) for x in b if x)
    ts = time_signal(rec)
    # only the runners decide; a fast girls time or a slow boys time is not evidence on its own
    if nb and wb - wa >= 2:
        rec['gender_fixed'] = other[rec['gender']]; a = b
        flipped_list.append((rec['event'], rec['date'], rec['meet'], rec['seconds'], rec['gender'], rec['legs'], na, nb, ts))
    d = rec['date']; sye = (d.year if d.month <= 7 else d.year + 1) if d is not None else None
    for x in a:
        if x: ran_relay[(x, rec['event'], sye)] += 1
linked = total = flipped = 0
for rec in order:
    g = rec.get('gender_fixed', rec['gender']); flipped += 'gender_fixed' in rec
    cur.execute("INSERT INTO relay_performances(event_id, meet_id, gender, mark, hand_timed, comments) VALUES (?,?,?,?,?,?)",
                (event_id[rec['event']], meet_id_for(rec), g, rec['seconds'], int(rec['hand']), rec['comments']))
    rid = cur.lastrowid
    for leg, (name, aid) in enumerate(zip(rec['legs'][:4], link_legs(rec, g, True)), 1):
        linked += aid is not None; total += 1
        cur.execute("INSERT INTO relay_performance_legs VALUES (?,?,?,?,?)", (rid, leg, name, aid, 'results'))
# ---------------- relay champions on file by surname only: find who they were
merged_sur = 0
def resolve_surname_champions():
    global merged_sur
    for sid_, last_, g_ in cur.execute("SELECT athlete_id, last_name, gender FROM athletes WHERE first_name IS NULL").fetchall():
        for tid, leg, yr, ev_, season_ in cur.execute("""SELECT l.relay_title_id, l.leg, t.year_won, t.event_id, t.season_id FROM relay_legs l
                                                       JOIN relay_titles t USING(relay_title_id) WHERE l.athlete_id = ?""", (sid_,)).fetchall():
            sye_ = yr + 1 if season_ == season_id['XC'] else yr
            cands_ = [a for (a,) in cur.execute("""SELECT athlete_id FROM athletes WHERE last_name = ? AND gender = ? AND first_name IS NOT NULL
                                                  AND grad_year BETWEEN ? AND ?""", (last_, g_, sye_, sye_ + 5))]
            if len(cands_) > 1:     # siblings: who ran that relay at a championship meet that season
                ran_ = [a for (a,) in cur.execute("""SELECT DISTINCT l.athlete_id FROM relay_performance_legs l JOIN relay_performances r USING(relay_performance_id)
                         JOIN meets m USING(meet_id) WHERE r.event_id = ? AND r.gender = ? AND m.season_id = ? AND CAST(substr(m.meet_date,1,4) AS INTEGER) = ?
                         AND (m.name LIKE '%state%' OR m.name LIKE '%DIAA%')""", (ev_, g_, season_, yr)) if a in cands_]
                cands_ = ran_
            if len(cands_) == 1 and not cur.execute("SELECT 1 FROM relay_legs WHERE relay_title_id = ? AND athlete_id = ?", (tid, cands_[0])).fetchone():
                cur.execute("UPDATE relay_legs SET athlete_id = ? WHERE relay_title_id = ? AND leg = ?", (cands_[0], tid, leg)); merged_sur += 1
        if not cur.execute("SELECT 1 FROM relay_legs WHERE athlete_id = ? UNION SELECT 1 FROM championships WHERE athlete_id = ? UNION SELECT 1 FROM performances WHERE athlete_id = ? UNION SELECT 1 FROM relay_performance_legs WHERE athlete_id = ?", (sid_,) * 4).fetchone():
            cur.execute("DELETE FROM athletes WHERE athlete_id = ?", (sid_,))

resolve_surname_champions()
report['relay title legs given a full name (surname only on the sheet)'] = merged_sur
report['relay title legs still surname only'] = cur.execute("SELECT COUNT(*) FROM relay_legs JOIN athletes USING(athlete_id) WHERE first_name IS NULL").fetchone()[0]
# ---------------- relays with no runners in the results: look elsewhere
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relay_names import parse_runners
def empty_relays():
    return cur.execute("""SELECT r.relay_performance_id, r.gender, r.event_id, r.meet_id, m.meet_date, m.season_id, r.mark, r.comments, m.name
                          FROM relay_performances r JOIN meets m USING(meet_id)
                          WHERE NOT EXISTS (SELECT 1 FROM relay_performance_legs l WHERE l.relay_performance_id = r.relay_performance_id)""").fetchall()
def put(rid, legs, source):
    for leg, (runner, aid) in enumerate(legs, 1):
        cur.execute("INSERT INTO relay_performance_legs VALUES (?,?,?,?,?)", (rid, leg, runner, aid, source))
    report['relays given runners from ' + source] += 1
ev_name = {v: k for k, v in event_id.items()}
name_of = {aid: ((f + ' ') if f else '') + l for aid, f, l, gy, g in people}
import datetime as _dt
# 0. line-ups found in published meet results (DIAA championship results, school news, state leader lists)
from relay_web import WEB_LINEUPS
for wd, kw, wg, wev, wmark, wnames, url in WEB_LINEUPS:
    cands = [r for r in empty_relays() if r[1] == wg and ev_name[r[2]] == wev and kw.lower() in (r[8] or '').lower()
             and ((r[4] and abs((_dt.date.fromisoformat(r[4]) - _dt.date.fromisoformat(wd)).days) <= 1)
                  or (not r[4] and wmark and abs(r[6] - wmark) < 0.05))]
    if not cands: report['published line-ups with no matching relay'] += 1; continue
    r = min(cands, key=lambda r: abs(r[6] - wmark) if wmark else 0)
    if wmark and abs(r[6] - wmark) > 1.0: report['published line-ups with no matching relay'] += 1; continue
    fake = {'legs': wnames, 'date': _dt.date.fromisoformat(wd), 'event': wev, 'meet': r[8], 'indoor': r[5] == season_id['Indoor']}
    if r[4] is None: fake['date'] = None
    ids = link_legs(fake, wg, True) if r[4] else [next((a for a, f, l, gy, gg in people if gg == wg and ((f or '') + ' ' + l).lower() == n.lower()), None) for n in wnames]
    put(r[0], list(zip(wnames, ids)), 'published results')
for rid, g, ev, mid, d, sid, mark, com, mname in empty_relays():
    # 1. names written in the comments, e.g. "Gregory(70-82 2:31.9) Clapp(74-89 2:43.4) ..."
    if com:
        names = parse_runners(com)
        if len(names) >= 3:
            fake = {'legs': names, 'date': _dt.date.fromisoformat(d) if d else None, 'event': ev_name[ev], 'meet': mname,
                    'indoor': sid == season_id['Indoor']}
            ids = link_legs(fake, g, True)
            if sum(x is not None for x in ids) >= 3:
                put(rid, list(zip(names, ids)), 'comments'); continue
    # 2. the same race entered twice on the same day, once with runners
    twin = cur.execute("""SELECT r.relay_performance_id FROM relay_performances r JOIN meets m USING(meet_id)
                          WHERE r.event_id = ? AND r.gender = ? AND m.meet_date IS ? AND ABS(r.mark - ?) < 0.3 AND r.relay_performance_id <> ?
                          AND EXISTS (SELECT 1 FROM relay_performance_legs l WHERE l.relay_performance_id = r.relay_performance_id AND l.source = 'results')""",
                       (ev, g, d, mark, rid)).fetchone()
    if twin and d:
        put(rid, cur.execute("SELECT runner, athlete_id FROM relay_performance_legs WHERE relay_performance_id = ? ORDER BY leg", twin).fetchall(),
            'same race entered twice'); continue
    # 3. a state championship race: the state title record lists the four runners
    if d and re.search(r"state champ|diaa", mname or '', re.I) and not re.search(r"invitational", mname or '', re.I):
        t = cur.execute("""SELECT relay_title_id FROM relay_titles WHERE event_id = ? AND gender = ? AND season_id = ? AND year_won = ?""",
                        (ev, g, sid, int(d[:4]))).fetchone()
        if t:
            legs = cur.execute("SELECT athlete_id FROM relay_legs WHERE relay_title_id = ? ORDER BY leg", t).fetchall()
            if len(legs) == 4:
                put(rid, [(name_of[a], a) for (a,) in legs], 'state title record'); continue
# 4. likely lineup: the same four athletes ran this relay at least twice within three weeks either side
for rid, g, ev, mid, d, sid, mark, com, mname in empty_relays():
    if not d: continue
    near = cur.execute("""SELECT r.relay_performance_id, m.meet_date FROM relay_performances r JOIN meets m USING(meet_id)
                          WHERE r.event_id = ? AND r.gender = ? AND m.season_id = ? AND m.meet_date IS NOT NULL
                          AND ABS(julianday(m.meet_date) - julianday(?)) <= 21
                          AND (SELECT COUNT(athlete_id) FROM relay_performance_legs l WHERE l.relay_performance_id = r.relay_performance_id AND l.source = 'results') = 4""",
                       (ev, g, sid, d)).fetchall()
    lineups = defaultdict(list)
    for nrid, nd in near:
        legs = tuple(a for (a,) in cur.execute("SELECT athlete_id FROM relay_performance_legs WHERE relay_performance_id = ? ORDER BY leg", (nrid,)))
        lineups[frozenset(legs)].append((abs((_dt.date.fromisoformat(nd) - _dt.date.fromisoformat(d)).days), legs))
    if not lineups: continue
    best = sorted(lineups.values(), key=len, reverse=True)
    if len(best[0]) >= 2 and len(best[0]) * 2 > len(near) and (len(best) == 1 or len(best[0]) > len(best[1])):
        legs = min(best[0])[1]
        put(rid, [(name_of[a], a) for a in legs], 'likely lineup')
resolve_surname_champions()     # again, now that published line-ups are in
report['relay title legs given a full name (surname only on the sheet)'] = merged_sur
report['relay title legs still surname only'] = cur.execute("SELECT COUNT(*) FROM relay_legs JOIN athletes USING(athlete_id) WHERE first_name IS NULL").fetchone()[0]
# ---------------- national honors
def _honor_target(d, g, ev, mark, who):
    if who == 'relay':
        row = cur.execute("""SELECT r.relay_performance_id FROM relay_performances r JOIN meets m USING(meet_id) JOIN events e USING(event_id)
                             WHERE e.name = ? AND r.gender = ? AND ABS(julianday(m.meet_date) - julianday(?)) <= 3 AND ABS(r.mark - ?) < 0.011""",
                          (ev, g, d, mark)).fetchone()
        assert row, ('national honor relay not found', d, ev, g, mark)
        return None, row[0]
    val = _inches(mark) if isinstance(mark, str) else mark
    first, last = who.split(' ', 1)
    row = cur.execute("""SELECT p.performance_id FROM performances p JOIN athletes a USING(athlete_id) JOIN meets m USING(meet_id) JOIN events e USING(event_id)
                         WHERE a.first_name = ? AND a.last_name = ? AND e.name = ? AND ABS(julianday(m.meet_date) - julianday(?)) <= 3 AND ABS(p.mark - ?) < 0.011""",
                      (first, last, ev, d, val)).fetchone()
    assert row, ('national honor performance not found', who, d, ev, mark)
    return row[0], None
for d, meet, g, ev, mark, division, who, url in NATIONAL_TITLES:
    pid, rid = _honor_target(d, g, ev, mark, who)
    cur.execute("INSERT INTO national_honors(performance_id, relay_performance_id, honor, place, division, source) VALUES (?,?,'National champion',1,?,?)", (pid, rid, division, url))
for d, g, ev, mark, division, who, url in PENN_RELAYS_TITLES:
    pid, rid = _honor_target(d, g, ev, mark, who)
    cur.execute("INSERT INTO national_honors(performance_id, relay_performance_id, honor, place, division, source) VALUES (?,?,'Penn Relays champion',1,?,?)", (pid, rid, division, url))
for place, d, meet, g, ev, mark, who, url in ALL_AMERICANS:
    pid, rid = _honor_target(d, g, ev, mark, who)
    cur.execute("INSERT INTO national_honors(performance_id, relay_performance_id, honor, place, division, source) VALUES (?,?,'All-American',?,'Championship',?)", (pid, rid, place, url))
for honor, who, g, ev, d, mark, official, as_of, url in STATE_HONORS:
    pid, rid = _honor_target(d, g, ev, mark, who)
    cur.execute("INSERT INTO state_honors(performance_id, relay_performance_id, honor, official_mark, as_of, source) VALUES (?,?,?,?,?,?)",
                (pid, rid, honor, official, as_of, url))
report['state honors (active records, DE #1)'] = cur.execute('SELECT COUNT(*) FROM state_honors').fetchone()[0]
report['national champions'] = cur.execute("SELECT COUNT(*) FROM national_honors WHERE honor = 'National champion'").fetchone()[0]
report['Penn Relays champions'] = cur.execute("SELECT COUNT(*) FROM national_honors WHERE honor = 'Penn Relays champion'").fetchone()[0]
report['All-American finishes'] = cur.execute("SELECT COUNT(*) FROM national_honors WHERE honor = 'All-American'").fetchone()[0]
report['relays still without runners'] = len(empty_relays())
report['relays moved to the other team (runners or time fit the other team)'] = flipped
import json as _j
open(os.path.join(os.path.dirname(OUT_DB), 'relay_team_fixes.txt'), 'w').write('\n'.join(map(str, flipped_list)))
report['relay legs recorded'] = total
report['relay legs linked to an athlete'] = linked
con.commit()
assert con.execute("PRAGMA foreign_key_check").fetchall() == []
assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
report['meets'] = con.execute("SELECT COUNT(*) FROM meets").fetchone()[0]

# ---------------- dump, parents before children
def lit(v):
    if v is None: return "NULL"
    if isinstance(v, (int, float)): return repr(v) if isinstance(v, float) else str(v)
    return "'" + str(v).replace("'", "''") + "'"
objs = con.execute("SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY rowid").fetchall()
order = {'table': 0, 'index': 1, 'trigger': 2, 'view': 3}
with open(OUT_SQL, 'w') as f:
    f.write("-- Tatnall School track & field: state titles, relays and every recorded performance (3NF)\n")
    f.write('-- Load with: sqlite3 "Tatnall State Titles.db" < "Tatnall State Titles.sql"\n')
    f.write("PRAGMA foreign_keys = ON;\nBEGIN TRANSACTION;\n")
    for t, n, sql in sorted(objs, key=lambda o: order[o[0]]):
        f.write(sql.strip() + ";\n")
    f.write("\n")
    for table in ["seasons", "event_categories", "events", "event_seasons", "athletes", "championships", "relay_titles",
                  "relay_legs", "meets", "event_conversions", "performances", "performance_conversions", "relay_performances", "relay_performance_legs", "national_honors", "state_honors"]:
        f.write(f"-- {table}\n")
        for row in con.execute(f"SELECT * FROM {table} ORDER BY rowid"):
            f.write(f"INSERT INTO {table} VALUES ({', '.join(lit(v) for v in row)});\n")
    f.write("COMMIT;\n")
con.close()
for k, v in report.items(): print(f"{v:6d}  {k}")
print("\n".join(sorted(set(link_notes))))
