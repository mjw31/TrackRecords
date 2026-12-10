"""Build the 3NF SQLite database of Tatnall state championships: individual titles AND relays.

Inputs: explode.json (individual titles from the sheet), relay_source.py (relay cells from the sheet).
Usage: python3 build_db_v2.py explode.json OUT.db OUT.sql
"""
import json, re, sqlite3, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from relay_source import RELAY_CELLS, EXPECTED_COUNTS, KNOWN_RELAY_RUNNERS, TOKEN_OVERRIDES

SRC, OUT_DB, OUT_SQL = sys.argv[1:4]
indiv = json.load(open(SRC))[1:]

SCHEMA = """
PRAGMA foreign_keys = ON;

-- Lookup: the three championship seasons
CREATE TABLE seasons (
    season_id   INTEGER PRIMARY KEY,
    code        TEXT NOT NULL UNIQUE CHECK (code IN ('XC','Indoor','Outdoor')),
    name        TEXT NOT NULL UNIQUE,
    sort_order  INTEGER NOT NULL UNIQUE
);

-- Lookup: event groups (category depends on the event, not on a title, so it has its own table)
CREATE TABLE event_categories (
    category_id INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE
);

CREATE TABLE events (
    event_id    INTEGER PRIMARY KEY,
    name        TEXT NOT NULL UNIQUE,
    category_id INTEGER NOT NULL REFERENCES event_categories(category_id)
);

-- Which events are contested in which season (blocks e.g. an indoor cross country title)
CREATE TABLE event_seasons (
    event_id    INTEGER NOT NULL REFERENCES events(event_id),
    season_id   INTEGER NOT NULL REFERENCES seasons(season_id),
    PRIMARY KEY (event_id, season_id)
);

-- One row per person: individual champions and relay runners.
-- first_name / grad_year are NULL when the record only lists a surname (or an initial, kept as e.g. 'A.').
CREATE TABLE athletes (
    athlete_id  INTEGER PRIMARY KEY,
    first_name  TEXT,
    last_name   TEXT NOT NULL,
    grad_year   INTEGER CHECK (grad_year BETWEEN 1950 AND 2100),
    gender      TEXT NOT NULL CHECK (gender IN ('Boys','Girls')),
    UNIQUE (first_name, last_name, gender, grad_year)   -- namesakes in different classes are different people
);

-- One row per individual state title
CREATE TABLE championships (
    championship_id INTEGER PRIMARY KEY,
    athlete_id      INTEGER NOT NULL REFERENCES athletes(athlete_id),
    event_id        INTEGER NOT NULL,
    season_id       INTEGER NOT NULL,
    year_won        INTEGER NOT NULL CHECK (year_won BETWEEN 1990 AND 2100),
    UNIQUE (athlete_id, event_id, season_id, year_won),
    FOREIGN KEY (event_id, season_id) REFERENCES event_seasons(event_id, season_id)
);

-- One row per relay state title (the team's title); mark and note as recorded on the sheet
CREATE TABLE relay_titles (
    relay_title_id  INTEGER PRIMARY KEY,
    event_id        INTEGER NOT NULL,
    season_id       INTEGER NOT NULL,
    gender          TEXT NOT NULL CHECK (gender IN ('Boys','Girls')),
    year_won        INTEGER NOT NULL CHECK (year_won BETWEEN 1990 AND 2100),
    mark            TEXT,
    note            TEXT,
    UNIQUE (event_id, season_id, gender, year_won),
    FOREIGN KEY (event_id, season_id) REFERENCES event_seasons(event_id, season_id)
);

-- One row per runner on a relay, in leg order (relays with unrecorded runners simply have no legs)
CREATE TABLE relay_legs (
    relay_title_id  INTEGER NOT NULL REFERENCES relay_titles(relay_title_id) ON DELETE CASCADE,
    leg             INTEGER NOT NULL CHECK (leg BETWEEN 1 AND 4),
    athlete_id      INTEGER NOT NULL REFERENCES athletes(athlete_id),
    PRIMARY KEY (relay_title_id, leg)
);

CREATE INDEX idx_champ_athlete ON championships(athlete_id);
CREATE INDEX idx_champ_event_season ON championships(event_id, season_id);
CREATE INDEX idx_champ_year ON championships(year_won);
CREATE INDEX idx_relay_year ON relay_titles(year_won);
CREATE INDEX idx_leg_athlete ON relay_legs(athlete_id);

-- Integrity rules that need a lookup
CREATE TRIGGER trg_relay_event_is_relay BEFORE INSERT ON relay_titles
WHEN (SELECT ec.name FROM events e JOIN event_categories ec ON ec.category_id = e.category_id
      WHERE e.event_id = NEW.event_id) <> 'Relays'
BEGIN SELECT RAISE(ABORT, 'relay_titles needs a relay event'); END;

CREATE TRIGGER trg_individual_event_not_relay BEFORE INSERT ON championships
WHEN (SELECT ec.name FROM events e JOIN event_categories ec ON ec.category_id = e.category_id
      WHERE e.event_id = NEW.event_id) = 'Relays'
BEGIN SELECT RAISE(ABORT, 'relay events belong in relay_titles'); END;

CREATE TRIGGER trg_leg_gender BEFORE INSERT ON relay_legs
WHEN (SELECT gender FROM athletes WHERE athlete_id = NEW.athlete_id)
  <> (SELECT gender FROM relay_titles WHERE relay_title_id = NEW.relay_title_id)
BEGIN SELECT RAISE(ABORT, 'runner gender must match the relay'); END;

CREATE TRIGGER trg_leg_gender_upd BEFORE UPDATE ON relay_legs
WHEN (SELECT gender FROM athletes WHERE athlete_id = NEW.athlete_id)
  <> (SELECT gender FROM relay_titles WHERE relay_title_id = NEW.relay_title_id)
BEGIN SELECT RAISE(ABORT, 'runner gender must match the relay'); END;

CREATE TRIGGER trg_leg_unique_runner BEFORE INSERT ON relay_legs
WHEN EXISTS (SELECT 1 FROM relay_legs WHERE relay_title_id = NEW.relay_title_id AND athlete_id = NEW.athlete_id)
BEGIN SELECT RAISE(ABORT, 'a runner can run only one leg of a relay'); END;

-- Readable views (computed, never stored, so they cannot drift)
CREATE VIEW v_athletes AS
SELECT athlete_id,
       CASE WHEN first_name IS NULL THEN last_name ELSE first_name || ' ' || last_name END AS athlete,
       first_name, last_name, grad_year, gender
FROM athletes;

CREATE VIEW v_championships AS
SELECT c.championship_id,
       a.grad_year                        AS graduation_year,
       a.athlete,
       a.gender,
       e.name                             AS event,
       ec.name                            AS event_category,
       s.code                             AS season,
       c.year_won
FROM championships c
JOIN v_athletes a        ON a.athlete_id = c.athlete_id
JOIN events e            ON e.event_id = c.event_id
JOIN event_categories ec ON ec.category_id = e.category_id
JOIN seasons s           ON s.season_id = c.season_id;

CREATE VIEW v_relay_legs AS
SELECT r.relay_title_id, r.year_won, s.code AS season, r.gender, e.name AS event,
       l.leg, a.athlete, a.grad_year
FROM relay_legs l
JOIN relay_titles r ON r.relay_title_id = l.relay_title_id
JOIN v_athletes a   ON a.athlete_id = l.athlete_id
JOIN events e       ON e.event_id = r.event_id
JOIN seasons s      ON s.season_id = r.season_id;

CREATE VIEW v_relay_titles AS
SELECT r.relay_title_id, r.year_won, s.code AS season, r.gender, e.name AS event,
       (SELECT group_concat(athlete, ', ') FROM
          (SELECT a.athlete FROM relay_legs l JOIN v_athletes a ON a.athlete_id = l.athlete_id
           WHERE l.relay_title_id = r.relay_title_id ORDER BY l.leg)) AS runners,
       r.mark, r.note
FROM relay_titles r
JOIN events e  ON e.event_id = r.event_id
JOIN seasons s ON s.season_id = r.season_id;

-- Every title, individual and relay, one row each
CREATE VIEW v_all_titles AS
SELECT 'Individual' AS title_type, gender, event, event_category, season, year_won,
       athlete AS athlete_or_team, graduation_year
FROM v_championships
UNION ALL
SELECT 'Relay', vr.gender, vr.event, 'Relays', vr.season, vr.year_won,
       COALESCE(vr.runners, 'Runners not recorded'), NULL
FROM v_relay_titles vr;

CREATE VIEW v_athlete_totals AS
SELECT a.athlete_id, a.athlete, a.grad_year, a.gender,
       (SELECT COUNT(*) FROM championships c JOIN seasons s ON s.season_id = c.season_id
         WHERE c.athlete_id = a.athlete_id AND s.code = 'XC')      AS xc_titles,
       (SELECT COUNT(*) FROM championships c JOIN seasons s ON s.season_id = c.season_id
         WHERE c.athlete_id = a.athlete_id AND s.code = 'Indoor')  AS indoor_titles,
       (SELECT COUNT(*) FROM championships c JOIN seasons s ON s.season_id = c.season_id
         WHERE c.athlete_id = a.athlete_id AND s.code = 'Outdoor') AS outdoor_titles,
       (SELECT COUNT(*) FROM championships c WHERE c.athlete_id = a.athlete_id) AS individual_titles,
       (SELECT COUNT(*) FROM relay_legs l WHERE l.athlete_id = a.athlete_id)    AS relay_titles,
       (SELECT COUNT(*) FROM championships c WHERE c.athlete_id = a.athlete_id)
     + (SELECT COUNT(*) FROM relay_legs l WHERE l.athlete_id = a.athlete_id)    AS total_titles
FROM v_athletes a;
"""

SEASONS = [("XC", "Cross Country", 1), ("Indoor", "Winter Track (Indoor)", 2), ("Outdoor", "Spring Track (Outdoor)", 3)]
CATEGORY = {
    "Cross Country": "Cross Country",
    "800m": "Distance", "1600m": "Distance", "3200m": "Distance",
    "55m": "Sprints", "100m": "Sprints", "200m": "Sprints", "400m": "Sprints",
    "55m Hurdles": "Hurdles", "100m Hurdles": "Hurdles", "300m Hurdles": "Hurdles",
    "High Jump": "Jumps", "Long Jump": "Jumps", "Triple Jump": "Jumps", "Pole Vault": "Jumps",
    "Shot Put": "Throws", "Discus": "Throws",
    "4x100m Relay": "Relays", "4x200m Relay": "Relays", "4x400m Relay": "Relays", "4x800m Relay": "Relays",
}
CAT_ORDER = ["Cross Country", "Distance", "Sprints", "Hurdles", "Jumps", "Throws", "Relays"]
EVENT_SEASONS = {
    "Cross Country": ["XC"],
    "55m": ["Indoor"], "55m Hurdles": ["Indoor"],
    "100m": ["Outdoor"], "100m Hurdles": ["Outdoor"], "300m Hurdles": ["Outdoor"], "Discus": ["Outdoor"],
    "200m": ["Indoor", "Outdoor"], "400m": ["Indoor", "Outdoor"], "800m": ["Indoor", "Outdoor"],
    "1600m": ["Indoor", "Outdoor"], "3200m": ["Indoor", "Outdoor"], "High Jump": ["Indoor", "Outdoor"],
    "Long Jump": ["Indoor", "Outdoor"], "Triple Jump": ["Indoor", "Outdoor"], "Pole Vault": ["Indoor", "Outdoor"],
    "Shot Put": ["Indoor", "Outdoor"],
    "4x100m Relay": ["Outdoor"], "4x200m Relay": ["Indoor", "Outdoor"],
    "4x400m Relay": ["Indoor", "Outdoor"], "4x800m Relay": ["Indoor", "Outdoor"],
}

GIRLS = {"Haley Pierce","Keelin Hays","Juliet Bottorff","Arianna Montgomery","Reagan Anderson","Katie Payne",
 "Katie Kershner","Lisa Klein","Kayla Woods","Simone Bessong","Meredith Lambert","Kimmi Woods","Tia Cooper",
 "Tyra Cooper","Alexis Tarlue","Julie Williams","Lydia Colasante","Lauryn Leech","Krissa Woods","Darian Harris",
 "Carly Simmons","Bree Gregory","Jenna McCartan","Katie Buenaga","Savannah Pankow","Carlita Kaliher",
 "Cereniti Johnson","Aziza Prince","Abby Downin","Ruby Schwelm"}
BOYS = {"Brian Sklodowski","Tyler Tate","Kyle Kershner","Jack Hagood","Nic Pizarro","Ben Pizarro","Sam Parsons",
 "Stephen Garrett","Declan McDonnell","Jeff Strojny","Napoleon Hernandez","Jarrett James","Ben Boswell",
 "Michael Flanagan","Steve Brown","Max Martire","Princely Muro","Kyle McFoy","Terran Mardis","Nick Robinson",
 "Joey Garrett","Dylan McCarthy","Max Hardin","Brendan Balthis","Chase Brothers","Gavin Leffler","Luke Kain"}
assert not GIRLS & BOYS
GENDER = {**{n: "Girls" for n in GIRLS}, **{n: "Boys" for n in BOYS}}

# ---------- people ----------
people = []          # dicts: first, last, grad, gender
def add_person(first, last, grad, gender):
    people.append(dict(first=first, last=last, grad=grad, gender=gender)); return len(people) - 1

grad_of = {}
for grad, name, ev, season, yr in indiv:
    if name in grad_of and grad_of[name] != int(grad):
        sys.exit(f"conflicting grad year for {name}")
    grad_of[name] = int(grad)
missing = set(grad_of) - set(GENDER)
if missing:
    sys.exit(f"no gender for {missing}")
pid_by_name = {}
for name in grad_of:
    first, last = name.split(" ", 1)
    pid_by_name[name] = add_person(first, last, grad_of[name], GENDER[name])
for first, last, grad, gender in KNOWN_RELAY_RUNNERS:
    pid_by_name[f"{first} {last}"] = add_person(first, last, grad, gender)

# canonical surname spelling (case-insensitive) from everyone seen so far
def canon_last(s):
    s = s.strip()
    for p in people:
        if p["last"].lower() == s.lower():
            return p["last"]
    return s if any(c.isupper() for c in s) else s[:1].upper() + s[1:]

# ---------- relays ----------
line_re = re.compile(r"^'(\d{2})\s*-\s*\((boys|girls)\)\s*(.*)$", re.I)
relays, link_log = [], []
for (event, gender), cells in RELAY_CELLS.items():
    n_here = 0
    for season, cell in cells.items():
        for raw in cell.splitlines():
            raw = raw.strip()
            if not raw:
                continue
            m = line_re.match(raw)
            if not m:
                sys.exit(f"cannot parse relay line: {raw!r}")
            yr, g, rest = 2000 + int(m.group(1)), m.group(2).capitalize(), m.group(3).strip()
            assert g == gender, raw
            mark = note = None
            mm = re.search(r"\(([\d:.]+)\)", rest)
            if mm:
                mark = mm.group(1); rest = rest.replace(mm.group(0), "")
            if "*" in rest:
                rest, note = rest.split("*", 1); note = note.strip()
            rest = rest.strip()
            tokens = [t.strip() for t in re.split(r",|-", rest) if t.strip()] if rest else []
            if tokens and len(tokens) != 4:
                sys.exit(f"expected 4 runners: {raw!r}")
            relays.append(dict(event=event, season=season, gender=gender, year=yr, mark=mark, note=note, tokens=tokens))
            n_here += 1
    if n_here != EXPECTED_COUNTS[(event, gender)]:
        sys.exit(f"{event} {gender}: parsed {n_here}, sheet says {EXPECTED_COUNTS[(event, gender)]}")

def in_school(p, year):
    return p["grad"] is not None and p["grad"] - 4 <= year <= p["grad"]

relay_only = {}   # (initial, last, gender) -> pid
for r in relays:
    used, legs = set(), []
    for tok in r["tokens"]:
        if (tok, r["gender"]) in TOKEN_OVERRIDES:
            f, l = TOKEN_OVERRIDES[(tok, r["gender"])]
            pid = pid_by_name[f"{f} {l}"]; how = "override"
        else:
            if "." in tok:
                ini, last = tok.split(".", 1)
            else:
                ini, last = None, tok
            last = canon_last(last)
            cands = [i for i, p in enumerate(people)
                     if p["gender"] == r["gender"] and p["last"] == last and p["grad"] is not None
                     and (ini is None or p["first"].lower().startswith(ini.lower()))
                     and in_school(p, r["year"]) and i not in used]
            cands.sort(key=lambda i: people[i]["grad"])
            if cands:
                pid = cands[0]; how = "linked" if len(cands) == 1 else f"linked (1 of {len(cands)})"
            else:
                key = (ini.capitalize() + "." if ini else None, last, r["gender"])
                if key[0] is None:   # surname only: reuse a relay-only runner with that surname if there is exactly one
                    same = [k for k in relay_only if k[1] == last and k[2] == r["gender"]]
                    if len(same) == 1:
                        key = same[0]
                if key not in relay_only:
                    relay_only[key] = add_person(key[0], last, None, r["gender"])
                pid = relay_only[key]; how = "relay-only"
        if pid in used:
            sys.exit(f"same runner twice on one relay: {r}")
        used.add(pid); legs.append(pid)
        p = people[pid]
        link_log.append((r["year"], r["season"], r["event"], r["gender"], tok,
                         f"{p['first'] or ''} {p['last']}".strip(), p["grad"], how))
    r["legs"] = legs

# ---------- write ----------
if os.path.exists(OUT_DB):
    os.remove(OUT_DB)
con = sqlite3.connect(OUT_DB)
con.executescript(SCHEMA)
cur = con.cursor()
season_id = {}
for code, name, order in SEASONS:
    cur.execute("INSERT INTO seasons(code,name,sort_order) VALUES (?,?,?)", (code, name, order)); season_id[code] = cur.lastrowid
cat_id = {}
for c in CAT_ORDER:
    cur.execute("INSERT INTO event_categories(name) VALUES (?)", (c,)); cat_id[c] = cur.lastrowid
event_id = {}
for ev in sorted(CATEGORY, key=lambda e: (CAT_ORDER.index(CATEGORY[e]), e)):
    cur.execute("INSERT INTO events(name,category_id) VALUES (?,?)", (ev, cat_id[CATEGORY[ev]])); event_id[ev] = cur.lastrowid
    for s in EVENT_SEASONS[ev]:
        cur.execute("INSERT INTO event_seasons VALUES (?,?)", (event_id[ev], season_id[s]))

order = sorted(range(len(people)), key=lambda i: (people[i]["last"], people[i]["first"] or "", people[i]["gender"]))
db_id = {}
for i in order:
    p = people[i]
    cur.execute("INSERT INTO athletes(first_name,last_name,grad_year,gender) VALUES (?,?,?,?)",
                (p["first"], p["last"], p["grad"], p["gender"])); db_id[i] = cur.lastrowid

for grad, name, ev, season, yr in sorted(indiv, key=lambda r: (int(r[4]), r[3], r[2], r[1])):
    cur.execute("INSERT INTO championships(athlete_id,event_id,season_id,year_won) VALUES (?,?,?,?)",
                (db_id[pid_by_name[name]], event_id[ev], season_id[season], int(yr)))

for r in sorted(relays, key=lambda r: (r["year"], season_id[r["season"]], r["event"], r["gender"])):
    cur.execute("INSERT INTO relay_titles(event_id,season_id,gender,year_won,mark,note) VALUES (?,?,?,?,?,?)",
                (event_id[r["event"]], season_id[r["season"]], r["gender"], r["year"], r["mark"], r["note"]))
    rid = cur.lastrowid
    for leg, pid in enumerate(r["legs"], 1):
        cur.execute("INSERT INTO relay_legs(relay_title_id,leg,athlete_id) VALUES (?,?,?)", (rid, leg, db_id[pid]))

con.commit()
assert con.execute("PRAGMA foreign_key_check").fetchall() == []
assert con.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

def lit(v):
    if v is None: return "NULL"
    if isinstance(v, (int, float)): return str(v)
    return "'" + str(v).replace("'", "''") + "'"
with open(OUT_SQL, "w") as f:
    f.write("-- Tatnall School state championships: individual titles and relays (3NF)\n")
    f.write('-- Load with: sqlite3 "Tatnall State Titles.db" < "Tatnall State Titles.sql"\n')
    f.write("BEGIN TRANSACTION;\n" + SCHEMA.strip() + "\n\n")
    for table in ["seasons", "event_categories", "events", "event_seasons", "athletes", "championships", "relay_titles", "relay_legs"]:
        f.write(f"-- {table}\n")
        for row in con.execute(f"SELECT * FROM {table} ORDER BY rowid"):
            f.write(f"INSERT INTO {table} VALUES ({', '.join(lit(v) for v in row)});\n")
        f.write("\n")
    f.write("COMMIT;\n")
con.close()

json.dump(link_log, open(os.path.join(os.path.dirname(OUT_DB), "relay_link_log.json"), "w"), indent=0)
print("ok:", len(indiv), "individual titles,", len(relays), "relays,", len(people), "people,",
      sum(1 for r in relays if r["legs"]), "relays with runners")
