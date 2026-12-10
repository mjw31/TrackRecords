"""Clean the TF_EXP.xlsx export (via tfx/raw.pkl) into individual performances and relay performances."""
import pickle, re, math, json
from collections import Counter, defaultdict
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from relay_names import parse_runners

raw = pd.DataFrame(pickle.load(open('tfx/raw.pkl', 'rb')))
report = Counter()

# ---------------- helpers
def s(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return ''
    return str(v).strip()

def fix_case(name):
    name = re.sub(r'\s+', ' ', name).strip()
    if not name: return name
    if name.islower() or name.isupper():
        name = ' '.join(w[:1].upper() + w[1:].lower() for w in name.split(' '))
        name = re.sub(r"\bMc([a-z])", lambda m: 'Mc' + m.group(1).upper(), name)
        name = re.sub(r"\bO'([a-z])", lambda m: "O'" + m.group(1).upper(), name)
    return name

EVENT_MAP = {
    '55m': '55m', '55 m': '55m', '55 M': '55m', '55M': '55m', '60m': '60m',
    '100 m': '100m', '100m': '100m', '100 M': '100m', '100M': '100m',
    '200 m': '200m', '200m': '200m', '200 M': '200m', '200M': '200m',
    '300m': '300m', '300 m': '300m', '300 M': '300m', '300M': '300m',
    '400 m': '400m', '400m': '400m', '400 M': '400m', '400M': '400m', '400 METER DASH': '400m',
    '500m': '500m', '600m': '600m', '600M': '600m',
    '800 m': '800m', '800m': '800m', '800 M': '800m',
    '1000m': '1000m', '1000 m': '1000m', '1000M': '1000m', '1500 M': '1500m',
    '1600 m': '1600m', '1600 M': '1600m', 'mile': 'Mile',
    '3000 M': '3000m', '3000 m': '3000m', '3200 M': '3200m', '3200 m': '3200m', '2 mile': '2 Mile',
    '5000 M': '5000m', '5000m': '5000m',
    '55mh': '55m Hurdles', '55MH': '55m Hurdles', '55mH': '55m Hurdles', '60mh': '60m Hurdles',
    '100 HH': '100m Hurdles', '100 hh': '100m Hurdles', '110 HH': '110m Hurdles',
    '300 IH': '300m Hurdles', '300 ih': '300m Hurdles', '400 IH': '400m Hurdles',
    'high jump': 'High Jump', 'long jump': 'Long Jump', 'long': 'Long Jump', 'triple jump': 'Triple Jump',
    'pole vault': 'Pole Vault', 'shot put': 'Shot Put', 'discus': 'Discus', 'javelin': 'Javelin',
}
def norm_event(e):
    e = re.sub(r'\s+', ' ', s(e))
    if e in EVENT_MAP: return EVENT_MAP[e]
    if e.lower() in EVENT_MAP: return EVENT_MAP[e.lower()]
    return None

FIELD = {'High Jump', 'Long Jump', 'Triple Jump', 'Pole Vault', 'Shot Put', 'Discus', 'Javelin'}
# fastest/longest plausible high-school marks; anything beyond is treated as a data-entry error
MIN_SECONDS = {'55m': 6.0, '60m': 6.5, '100m': 9.9, '200m': 20.3, '300m': 32.0, '400m': 45.0, '500m': 60.0, '600m': 75.0,
               '800m': 105.0, '1000m': 140.0, '1500m': 220.0, 'Mile': 235.0, '1600m': 235.0, '3000m': 480.0, '3200m': 520.0,
               '2 Mile': 520.0, '5000m': 840.0, '55m Hurdles': 7.0, '60m Hurdles': 7.5, '100m Hurdles': 12.5,
               '110m Hurdles': 13.0, '300m Hurdles': 35.0, '400m Hurdles': 50.0}
MAX_SECONDS = {k: v * 3.2 for k, v in MIN_SECONDS.items()}   # generous: walkers / middle-schoolers stay in
MAX_INCHES = {'High Jump': 90, 'Long Jump': 300, 'Triple Jump': 600, 'Pole Vault': 216, 'Shot Put': 840, 'Discus': 2400, 'Javelin': 2700}
MIN_INCHES = {'High Jump': 30, 'Long Jump': 60, 'Triple Jump': 120, 'Pole Vault': 48, 'Shot Put': 72, 'Discus': 180, 'Javelin': 180}

RELAY_MAP = [
    (r'^(400 m relay)$', '4x100m Relay'), (r'^(800 m relay|800 m)$', '4x200m Relay'),
    (r'^1600 relay', '4x400m Relay'), (r'^3200 relay', '4x800m Relay'),
    (r'^4 x 1600 relay$', '4x1600m Relay'), (r'^4 x mile relays$', '4xMile Relay'),
    (r'^distance medley$', 'Distance Medley Relay'), (r'^sprint medley$', 'Sprint Medley Relay'),
    (r'^swedish medley', 'Swedish Medley Relay'), (r'shuttle hurdle relay$', 'Shuttle Hurdle Relay'),
]
def norm_relay(v):
    v = re.sub(r'\s+', ' ', s(v)).lower()
    for pat, name in RELAY_MAP:
        if re.search(pat, v): return name
    return None
EVENT_TO_RELAY = {'400m': '4x100m Relay', '800m': '4x200m Relay', '1600m': '4x400m Relay', '3200m': '4x800m Relay'}

def parse_time_text(t):
    """'4:55.83', '11.7h', '12:004.40', '2:19.37\\n' -> seconds or None"""
    t = s(t).lower().replace('ih', '').replace('h', '').replace('i', '').strip()
    m = re.match(r'^(?:(\d+):)?0*(\d+(?:\.\d+)?)$', t)
    if not m: return None
    return (int(m.group(1)) * 60 if m.group(1) else 0) + float(m.group(2))

SHORT = {'55m', '60m', '100m', '200m', '300m', '55m Hurdles', '60m Hurdles', '100m Hurdles', '110m Hurdles', '300m Hurdles',
         '4x100m Relay', '4x200m Relay', 'Shuttle Hurdle Relay', 'Swedish Medley Relay'}
def hand_adjust(ev):            # FAT-equivalent conversion the coach's database uses
    return 0.24 if ev in SHORT else 0.14
HAND_RE = re.compile(r'\(?\s*:?([\d:.]+)\s*i?\s*h?\s*hand\s*time', re.I)
def recover_hand(comments, ev, stored):
    m = HAND_RE.search(comments or '')
    if not m: return None
    raw = parse_time_text(m.group(1))
    if raw is None: return None
    for extra in (0, 60, 120, 180):            # '(14.8 hand time)' for a 1:14.8
        if abs(raw + extra + hand_adjust(ev) - stored) <= 0.3:
            return round(raw + extra, 1)
    return None

# The database stores some races as a converted equivalent (3000m -> 3200m, mile -> 1600m, ...);
# the race actually run is in the comments. Recover it; keep the database's conversion alongside.
TIME_RE = re.compile(r'(\d{1,2}:\d{2}(?:\.\d+)?)')
CONV = {  # stored event -> [(actual event, keyword pattern, expected stored/actual ratio range)]
    '3200m': [('3000m', r'3000|\b3k\b', (1.045, 1.095)), ('2 Mile', r'2\s*-?\s*mile|two mile', (0.985, 1.0)),
              ('5000m', r'5000|\b5k\b', (0.58, 0.68))],
    '1600m': [('1500m', r'1500', (1.045, 1.095)), ('Mile', r'mile', (0.985, 1.0))],
}
def recover_distance(comments, ev, stored):
    if ev not in CONV or not comments: return None
    text = comments.lower()
    for m in TIME_RE.finditer(comments):
        t = parse_time_text(m.group(1))
        if not t: continue
        ratio = stored / t
        for actual, kw, (lo, hi) in CONV[ev]:
            if lo <= ratio <= hi and (re.search(kw, text) or not any(re.search(k, text) for _, k, _ in CONV[ev])):
                return actual, t, len(m.group(1).split('.')[-1]) == 1 if '.' in m.group(1) else False
    return None

def parse_field(t):
    t = s(t).replace('’', "'").replace('”', '"').replace('″', '"')
    m = re.match(r'^\s*(\d+)\s*[-\'"]\s*(\d*(?:\.\d+)?)\s*["\-]*\s*i?\s*$', t)
    if not m: return None
    inches = float(m.group(2)) if m.group(2) else 0.0
    if inches >= 12: return None
    return int(m.group(1)) * 12 + inches

def contest_date(v):
    if v is None or (isinstance(v, float) and math.isnan(v)): return None
    ts = pd.Timestamp(v)
    if ts.year == 1907: ts = ts.replace(year=2007)      # a Dec 2007 time trial entered as 1907
    if ts.year < 1960 or ts.year > 2026: return None
    return ts

def school_year_end(ts):
    return ts.year if ts.month <= 7 else ts.year + 1

def is_relay_name(fn, ln):
    t = (fn + ' ' + ln).lower()
    return bool(re.search(r'\brelay|\bteam\b', t))

# ---------------- pass 1: classify rows
indiv, relays = [], []
for i, r in raw.iterrows():
    fn, ln = s(r['First Name']), s(r['Last Name'])
    if fn.lower() in ('first name',) or s(r['Event']).lower() == 'event':
        report['header rows'] += 1; continue
    g = s(r['Gender']).lower()
    gender = {'male': 'Boys', 'female': 'Girls'}.get(g)
    if not gender:
        report['no gender (dropped)'] += 1; continue
    ts = contest_date(r['Date of Contest'])
    tt = s(r['time_together'])
    indoor = s(r['indoorPerformance']).lower() == 'i' or tt.lower().endswith(('i', 'ih')) or s(r['FieldPerformance']).lower().endswith('i')
    hand = str(r['handtimes']).startswith('2') or tt.lower().endswith('h')
    meet = re.sub(r'\s+', ' ', s(r['Opponent'])) or None
    if meet and re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}', meet):    # a date typed into the meet field
        if ts is None: ts = pd.Timestamp(meet)
        meet = None
    comments = s(r['race_comments']) or None
    relay_type = norm_relay(r['relays'])

    if is_relay_name(fn, ln):
        rt = relay_type or EVENT_TO_RELAY.get(norm_event(r['Event']))
        if not rt:
            ev = s(r['Event']).lower()
            rt = 'Distance Medley Relay' if 'distance medley' in ev else 'Sprint Medley Relay' if 'sprint medley' in ev else None
        mins = r['total_seconds']
        if not rt or mins is None or (isinstance(mins, float) and math.isnan(mins)):
            report['relay rows without type or time (dropped)'] += 1; continue
        sec = float(mins) * 60
        if s(r['convertedTime']).lower() == 'yes':
            raw_hand = recover_hand(comments, rt, sec)
            if raw_hand is not None: sec, hand = raw_hand, True; report['relay hand times recovered'] += 1
        sec = round(sec, 1 if hand else 2)
        RELAY_MIN = {'4x100m Relay': 40, '4x200m Relay': 85, '4x400m Relay': 190, '4x800m Relay': 440, '4x1600m Relay': 1000,
                     '4xMile Relay': 1000, 'Distance Medley Relay': 580, 'Sprint Medley Relay': 200,
                     'Swedish Medley Relay': 110, 'Shuttle Hurdle Relay': 55}
        if not (RELAY_MIN[rt] <= sec <= RELAY_MIN[rt] * 3):
            report['relay times outside plausible range (excluded)'] += 1; continue
        legs = parse_runners(s(r['relay names']))
        if len(legs) < 4:
            named = [s(r[f'relayname{k}']) for k in range(1, 5)]
            alt = parse_runners(', '.join(x for x in named if x)) if sum(1 for x in named if x) >= 3 else []
            legs = alt if len(alt) > len(legs) else legs
        if len(legs) < 4:
            alt = parse_runners(s(r['splits']))
            legs = alt if len(alt) > len(legs) else legs
        if legs: report['relays with runners found'] += 1
        relays.append(dict(src=i, gender=gender, event=rt, seconds=sec, hand=hand, indoor=indoor, date=ts, meet=meet,
                           legs=legs[:4] if len(legs) >= 4 else legs, comments=comments))
        continue

    ev = norm_event(r['Event'])
    if not ev:
        report['individual rows without a usable event (dropped)'] += 1; continue
    split = relay_type is not None            # a named athlete's leg in a relay, not an open mark
    if ev in FIELD:
        inches = parse_field(r['FieldPerformance'])
        if inches is None:
            report['field marks unreadable (dropped)'] += 1; continue
        if not (MIN_INCHES[ev] <= inches <= MAX_INCHES[ev]):
            report['field marks outside plausible range (excluded)'] += 1; continue
        mark, units = inches, 'in'
    else:
        mins = r['total_seconds']
        txt = parse_time_text(tt)
        sec = None if mins is None or (isinstance(mins, float) and math.isnan(mins)) else float(mins) * 60
        if txt is not None and (sec is None or abs(sec - txt) > 0.06):
            if sec is not None: report['stored time disagreed with written mark (written mark used)'] += 1
            sec = txt
        if sec is None or sec <= 0:
            report['times unreadable (dropped)'] += 1; continue
        converted, conv = False, None
        if s(r['convertedTime']).lower() == 'yes':
            raw_hand = recover_hand(comments, ev, sec)
            dist = None if raw_hand is not None else recover_distance(comments, ev, sec)
            if raw_hand is not None:
                sec, hand = raw_hand, True; report['hand times recovered from comments'] += 1
            elif dist is not None:
                conv = (ev, round(sec, 2))                     # the database's converted equivalent
                ev, sec, hand = dist[0], dist[1], dist[2]
                report[f'real {ev} races recovered from converted {conv[0]} marks'] += 1
            else:
                hand, converted = False, True; report['converted marks with no recoverable original (kept, flagged)'] += 1
        sec = round(sec, 1 if hand else 2)
        if not (MIN_SECONDS[ev] <= sec <= MAX_SECONDS[ev]):
            report['times outside plausible range (excluded)'] += 1; continue
        mark, units = sec, 's'
    if units == 'in': converted, conv = False, None
    grade = r['Grade']
    grade = int(grade) if grade is not None and not (isinstance(grade, float) and math.isnan(grade)) and 5 <= grade <= 12 else None
    indiv.append(dict(src=i, first=fix_case(fn), last=fix_case(ln), gender=gender, event=ev, mark=mark, units=units, hand=hand and units == 's',
                      indoor=indoor, date=ts, meet=meet, grade=grade, relay_split=split, comments=comments, converted=converted,
                      conv=conv if units == 's' else None))

INDOOR_ONLY = {'55m', '55m Hurdles', '60m', '60m Hurdles', '300m', '500m', '600m', '1000m'}   # per the coach: 300/500/600/1000 are indoor-only
# a "300m" at a spring outdoor meet is a 300m hurdles race filed under the wrong event
for r in indiv:
    if r['event'] == '300m' and not r['indoor'] and r['date'] is not None and 4 <= r['date'].month <= 6:
        r['event'] = '300m Hurdles'; report['spring outdoor "300m" results moved to 300m hurdles'] += 1
OUTDOOR_ONLY = {'100m', '100m Hurdles', '110m Hurdles', '300m Hurdles', '400m Hurdles', 'Discus', 'Javelin',
                '4x100m Relay', '4x1600m Relay', 'Swedish Medley Relay'}
meet_rows = defaultdict(list)
for rec in indiv + relays:
    meet_rows[(rec['meet'], rec['date'])].append(rec)
for (meet, dt), recs in meet_rows.items():
    if meet is None and dt is None: continue
    n_in = sum(r['indoor'] for r in recs)
    indoor_meet = any(r['event'] in INDOOR_ONLY for r in recs) or n_in * 2 > len(recs) or 'indoor' in (meet or '').lower()
    if indoor_meet:
        for r in recs:
            if not r['indoor'] and r['event'] not in OUTDOOR_ONLY:
                r['indoor'] = True; report['results at indoor meets missing the indoor flag (set to indoor)'] += 1
for r in indiv + relays:
    if not r['indoor'] and r['event'] in INDOOR_ONLY:
        r['indoor'] = True; report['indoor-only event results missing the indoor flag (set to indoor)'] += 1
report['individual performances kept'] = len(indiv)
report['relay performances kept'] = len(relays)

# ---------------- pass 2: athletes (name + gender + graduating class)
for p in indiv:
    p['grad'] = school_year_end(p['date']) + 12 - p['grade'] if (p['date'] is not None and p['grade']) else None
by_name = defaultdict(list)
for p in indiv:
    by_name[(p['first'], p['last'], p['gender'])].append(p)
for key, ps in by_name.items():
    c = Counter(p['grad'] for p in ps if p['grad'])
    if not c:
        for p in ps: p['akey'] = key + (None,)
        continue
    # a grade typo puts a row 1 year off; real namesakes are further apart
    clusters = []
    for gy, n in c.most_common():
        for cl in clusters:
            if abs(cl[0] - gy) <= 1: cl[1][gy] = n; break
        else:
            clusters.append((gy, {gy: n}))
    for p in ps:
        if p['grad'] is None:
            best = clusters[0][0]
        else:
            best = next(cl[0] for cl in clusters if p['grad'] in cl[1])
        if p['grad'] is not None and p['grad'] != best: report['grade typos corrected (1 year off)'] += 1
        p['akey'] = key + (best,)
    if len(clusters) > 1: report['names shared by different athletes (split by class)'] += 1

# merges confirmed by the coach
MANUAL = {('Michael', 'Wolfe', 'Boys', 2023): ('Michael', 'Wolfe', 'Boys', 2021)}
for p in indiv:
    if p['akey'] in MANUAL:
        p['akey'] = MANUAL[p['akey']]; report['coach-confirmed merges (rows)'] += 1
# nickname merge: same last name, gender, class; one first name is a prefix of the other (Seb/Sebastian, Nic/Nicolas)
groups = defaultdict(set)
for p in indiv: groups[(p['akey'][1], p['akey'][2], p['akey'][3])].add(p['akey'][0])
rename = {}
for (last, g, gy), firsts in groups.items():
    for a in firsts:
        longer = [b for b in firsts if b != a and len(b) > len(a) and b.lower().startswith(a.lower()) and len(a) >= 2]
        if len(longer) == 1:
            rename[(a, last, g, gy)] = (longer[0], last, g, gy)
# spelling variants: same last name, gender, class and a near-identical first name (Napolean/Napoleon)
import difflib
for (last, g, gy), firsts in groups.items():
    fl = sorted(firsts)
    for a in fl:
        for b in fl:
            if a < b and (a, last, g, gy) not in rename and (b, last, g, gy) not in rename and len(a) >= 4 \
               and difflib.SequenceMatcher(None, a.lower(), b.lower()).ratio() >= 0.85:
                na = sum(1 for p in indiv if p['akey'] == (a, last, g, gy)); nb = sum(1 for p in indiv if p['akey'] == (b, last, g, gy))
                keep, drop = (a, b) if na >= nb else (b, a)
                rename[(drop, last, g, gy)] = (keep, last, g, gy)
for p in indiv:
    if p['akey'] in rename:
        p['akey'] = rename[p['akey']]; report['nickname / spelling-variant rows merged'] += 1

report['athletes'] = len({p['akey'] for p in indiv})
pickle.dump({'indiv': indiv, 'relays': relays, 'nick': {str(k): str(v) for k, v in rename.items()}}, open('tfx/clean.pkl', 'wb'))
for k, v in report.items(): print(f'{v:6d}  {k}')
print('nickname merges:', sorted({(k[0], v[0], k[1]) for k, v in rename.items()}))
print('events:', Counter(p['event'] for p in indiv).most_common())
print('relay events:', Counter(r['event'] for r in relays).most_common())
