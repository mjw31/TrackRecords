"""Merge results collected from Tatnall's MileSplit meet pages (data/milesplit_results.json) into the cleaned
result lists before the database is built.

The weekly updater appends to data/milesplit_results.json; this module never edits it. Results already in the
team database (same athlete, event, within 3 days, same mark) are skipped, so re-running is safe.

JSON layout:
{
  "meets":   {"<meet id>": {"name": str, "date": "YYYY-MM-DD", "season": "indoor"|"outdoor"|"xc", "url": str, "checked": "YYYY-MM-DD"}},
  "results": [{"meet_id": str, "date": "YYYY-MM-DD", "meet": str, "season": "indoor"|"outdoor", "gender": "Boys"|"Girls",
               "first": str, "last": str, "grade": int|null, "event": str, "mark": str, "place": str, "round": str, "division": str}],
  "relays":  [{"meet_id": str, "date": "YYYY-MM-DD", "meet": str, "season": "indoor"|"outdoor", "gender": "Boys"|"Girls",
               "event": str, "mark": str, "place": str, "round": str, "division": str, "runners": [str, ...]}]
}
"""
import json, os, re
import pandas as pd

EVENT_NAMES = {
    '55 meter dash': '55m', '60 meter dash': '60m', '100 meter dash': '100m', '200 meter dash': '200m', '300 meter dash': '300m',
    '400 meter dash': '400m', '500 meter dash': '500m', '600 meter run': '600m', '800 meter run': '800m', '1000 meter run': '1000m',
    '1500 meter run': '1500m', '1600 meter run': '1600m', 'one mile run': 'Mile', '1 mile run': 'Mile', 'mile run': 'Mile',
    '3000 meter run': '3000m', '3200 meter run': '3200m', '2 mile run': '2 Mile', 'two mile run': '2 Mile', '5000 meter run': '5000m',
    '55 meter hurdles': '55m Hurdles', '60 meter hurdles': '60m Hurdles', '100 meter hurdles': '100m Hurdles',
    '110 meter hurdles': '110m Hurdles', '300 meter hurdles': '300m Hurdles', '400 meter hurdles': '400m Hurdles',
    'high jump': 'High Jump', 'long jump': 'Long Jump', 'triple jump': 'Triple Jump', 'pole vault': 'Pole Vault',
    'shot put': 'Shot Put', 'discus': 'Discus', 'discus throw': 'Discus', 'javelin': 'Javelin', 'javelin throw': 'Javelin',
    '4x100 meter relay': '4x100m Relay', '4x200 meter relay': '4x200m Relay', '4x400 meter relay': '4x400m Relay',
    '4x800 meter relay': '4x800m Relay', '4x1600 meter relay': '4x1600m Relay', '4xmile relay': '4xMile Relay', '4x mile relay': '4xMile Relay',
    'distance medley relay': 'Distance Medley Relay', 'sprint medley relay': 'Sprint Medley Relay',
    'swedish medley relay': 'Swedish Medley Relay', 'shuttle hurdle relay': 'Shuttle Hurdle Relay',
}
FIELD = {'High Jump', 'Long Jump', 'Triple Jump', 'Pole Vault', 'Shot Put', 'Discus', 'Javelin'}


def norm_event(name):
    n = re.sub(r'\s+', ' ', name.strip().lower().replace('-', ' '))
    if name in EVENT_NAMES.values():
        return name
    return EVENT_NAMES.get(n)


def parse_mark(mark, event):
    m = str(mark).strip().split()[0].rstrip('hH*')
    if event in FIELD:
        if '-' in m:
            ft, inch = m.split('-', 1)
            return int(ft) * 12 + float(inch or 0)
        if m.endswith('m'):
            return float(m[:-1]) / 0.0254
        return None
    parts = m.split(':')
    try:
        sec = 0.0
        for p in parts:
            sec = sec * 60 + float(p)
        return sec
    except ValueError:
        return None


def school_year(d):
    return d.year if d.month <= 7 else d.year + 1


def add_milesplit(indiv, relays, report, path='data/milesplit_results.json'):
    if not os.path.exists(path):
        return
    data = json.load(open(path))
    keys = {}
    for r in indiv:
        keys.setdefault((r['first'], r['last'], r['gender']), set()).add(r['akey'])
    for i, x in enumerate(data.get('results', [])):
        ev = norm_event(x['event'])
        if not ev:
            report['MileSplit results skipped (event not tracked)'] += 1; continue
        val = parse_mark(x['mark'], ev)
        if val is None:
            report['MileSplit results skipped (no mark: DNF/DNS/NH)'] += 1; continue
        dt = pd.Timestamp(x['date'])
        g, first, last = x['gender'], x['first'].strip(), x['last'].strip()
        grade = x.get('grade')
        grad = school_year(dt) + (12 - int(grade)) if grade else None
        cands = keys.get((first, last, g), set())
        if grad is not None:
            near = [k for k in cands if k[3] is not None and abs(k[3] - grad) <= 1]
            undated = [k for k in cands if k[3] is None]
            cands = set(near) if near else (set(undated) if len(cands) == 1 and undated else set())
        if len(cands) > 1:
            report['MileSplit results skipped (ambiguous athlete)'] += 1; continue
        akey = next(iter(cands)) if cands else (first, last, g, grad)
        if not cands:
            keys.setdefault((first, last, g), set()).add(akey)
            report['MileSplit athletes new to the database'] += 1
        if any(r['akey'] == akey and r['event'] == ev and r['date'] is not None and abs((r['date'] - dt).days) <= 3
               and abs(r['mark'] - val) < 0.005 for r in indiv):
            report['MileSplit results already in the database'] += 1; continue
        note = ', '.join(v for v in (x.get('place'), x.get('round'), x.get('division')) if v)
        indiv.append(dict(src=-100000 - i, first=first, last=last, gender=g, event=ev, mark=val,
                          units='in' if ev in FIELD else 's', hand=str(x['mark']).strip().endswith(('h', 'H')),
                          indoor=x.get('season') == 'indoor', date=dt, meet=x['meet'], grade=int(grade) if grade else None,
                          relay_split=False, comments=f"{note} (MileSplit meet {x['meet_id']})", converted=False, conv=None,
                          grad=akey[3], akey=akey))
        report['MileSplit results added'] += 1
    for i, x in enumerate(data.get('relays', [])):
        ev = norm_event(x['event'])
        val = parse_mark(x['mark'], ev) if ev else None
        if not ev or val is None:
            report['MileSplit relays skipped'] += 1; continue
        dt = pd.Timestamp(x['date'])
        if any(r['gender'] == x['gender'] and r['event'] == ev and r['date'] is not None and abs((r['date'] - dt).days) <= 3
               and abs(r['seconds'] - val) < 0.011 for r in relays):
            report['MileSplit relays already in the database'] += 1; continue
        note = ', '.join(v for v in (x.get('place'), x.get('round'), x.get('division')) if v)
        relays.append(dict(src=-200000 - i, gender=x['gender'], event=ev, seconds=val, hand=str(x['mark']).strip().endswith(('h', 'H')),
                           indoor=x.get('season') == 'indoor', date=dt, meet=x['meet'], legs=list(x.get('runners') or []),
                           comments=f"{note} (MileSplit meet {x['meet_id']})"))
        report['MileSplit relays added'] += 1
