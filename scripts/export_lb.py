import sqlite3, json, sys
from collections import defaultdict
db, out = sys.argv[1], sys.argv[2]
c = sqlite3.connect(db)
q = lambda s, *a: c.execute(s, a).fetchall()
ev_rows = q("""SELECT e.name, ec.name, e.measure FROM events e JOIN event_categories ec USING(category_id)
               WHERE e.event_id IN (SELECT event_id FROM performances UNION SELECT event_id FROM relay_performances)""")
ORDER = ['55m','60m','100m','200m','300m','400m','500m','600m','800m','1000m','1500m','1600m','Mile','3000m','3200m','2 Mile','5000m',
         '55m Hurdles','60m Hurdles','100m Hurdles','110m Hurdles','300m Hurdles','400m Hurdles',
         'High Jump','Long Jump','Triple Jump','Pole Vault','Shot Put','Discus','Javelin',
         '4x100m Relay','4x200m Relay','4x400m Relay','4x800m Relay','4x1600m Relay','4xMile Relay',
         'Sprint Medley Relay','Distance Medley Relay','Swedish Medley Relay','Shuttle Hurdle Relay']
events = sorted(ev_rows, key=lambda r: ORDER.index(r[0]))
E = [[n, cat, m] for n, cat, m in events]; ei = {r[0]: i for i, r in enumerate(E)}
ath = {}
def aidx(aid, name, grad, g):
    if aid not in ath: ath[aid] = [len(ath), name, grad, g]
    return ath[aid][0]
meets = {}
def midx(name):
    name = name or ''
    if name not in meets: meets[name] = len(meets)
    return meets[name]
S = {'Indoor': 0, 'Outdoor': 1}
# every athlete's best per event/season/grade (grades 5-12); client builds overall (9-12) and grade lists from these
B = []
for r in q("""SELECT athlete_id, athlete, grad_year, gender, event, season, grade, mark, mark_display, rank_mark, year, meet, converted,
                     converted_from FROM v_bests_by_grade"""):
    aid, name, grad, g, ev, sea, grade, mark, disp, rk, yr, meet, conv, cfrom = r
    B.append([aidx(aid, name, grad, g), ei[ev], S[sea], grade, round(rk, 3), disp, yr, midx(meet), conv, cfrom or ''])
# relays: every performance (client shows best per year)
R = []
legs = defaultdict(list)
for rid, runner, aid, name, grad, g in q("""SELECT l.relay_performance_id, l.runner, a.athlete_id, a.athlete, a.grad_year, a.gender
                                   FROM relay_performance_legs l LEFT JOIN v_athletes a ON a.athlete_id = l.athlete_id ORDER BY l.relay_performance_id, l.leg"""):
    legs[rid].append(aidx(aid, name, grad, g) if aid else runner)
SRC = {None: '', 'results': '', 'published results': 'P', 'comments': '', 'same race entered twice': '', 'state title record': 'T', 'likely lineup': 'L', 'mixed': ''}
rel_ids = []
for r in q("""SELECT relay_performance_id, gender, event, season, rank_mark, mark_display, year, meet, runners, runners_source FROM v_relay_performances"""):
    rid, g, ev, sea, rk, disp, yr, meet, runners, rsrc = r
    rel_ids.append(rid)
    R.append([0 if g == 'Girls' else 1, ei[ev], S[sea], round(rk, 3), disp, yr, midx(meet), runners or '', legs.get(rid, []), SRC.get(rsrc, '')])
# record progressions (high school, dated)
def prog(view):
    out = []
    for r in q(f"""SELECT athlete_id, athlete, grad_year, gender, event, season, grade, rank_mark, mark_display, meet_date, meet,
                         converted, converted_from FROM {view} ORDER BY event, gender, season, meet_date, performance_id"""):
        aid, name, grad, g, ev, sea, grade, rk, disp, d, meet, conv, cfrom = r
        out.append([aidx(aid, name, grad, g), ei[ev], S[sea], grade, round(rk, 3), disp, d, midx(meet), conv, cfrom or ''])
    return out
P = prog('v_record_progression')
# state titles per athlete (individual and relay legs), from the titles tables in the same database
TT = []
for aid, name, grad, g, ev, sea, yr, kind in q("""
    SELECT a.athlete_id, a.athlete, a.grad_year, a.gender, e.name, s.code, c.year_won, 'I'
    FROM championships c JOIN v_athletes a ON a.athlete_id = c.athlete_id JOIN events e ON e.event_id = c.event_id
    JOIN seasons s ON s.season_id = c.season_id
    UNION ALL
    SELECT a.athlete_id, a.athlete, a.grad_year, a.gender, e.name, s.code, r.year_won, 'R'
    FROM relay_legs l JOIN relay_titles r ON r.relay_title_id = l.relay_title_id JOIN v_athletes a ON a.athlete_id = l.athlete_id
    JOIN events e ON e.event_id = r.event_id JOIN seasons s ON s.season_id = r.season_id"""):
    TT.append([aidx(aid, name, grad, g), ev, sea, yr, kind])
TT.sort(key=lambda t: (t[0], t[3], t[2], t[1]))
# career span per athlete
CAREER = {}
for aid, n, n_meets, y0, y1 in q("""SELECT p.athlete_id, COUNT(*), COUNT(DISTINCT p.meet_id), MIN(substr(m.meet_date,1,4)), MAX(substr(m.meet_date,1,4))
                                FROM performances p JOIN meets m ON m.meet_id = p.meet_id GROUP BY p.athlete_id"""):
    CAREER[aid] = [n, n_meets, int(y0) if y0 else None, int(y1) if y1 else None]
A = [None] * len(ath)
for aid, (i, name, grad, g) in ath.items():
    A[i] = [name, grad, 0 if g == 'Girls' else 1, aid] + CAREER.get(aid, [0, 0, None, None])
M = [None] * len(meets)
for name, i in meets.items(): M[i] = name
# national honors: [athlete indexes, event, season, year, mark, meet, division, relay row index or -1, 'C'|'A', place]
NT = []
rel_row = {rid: i for i, rid in enumerate(rel_ids)}
for nid, honor, place, division, event, season, meet, yr, disp, aid, name, grad, g, rid in q("""
        SELECT n.national_honor_id, n.honor, n.place, n.division, n.event, n.season, n.meet, n.year, n.mark_display, a.athlete_id, a.athlete, a.grad_year, a.gender, n.relay_performance_id
        FROM v_national_honors n LEFT JOIN v_athletes a ON a.athlete_id = n.athlete_id ORDER BY n.meet_date"""):
    who = [aidx(aid, name, grad, g)] if rid is None else [x for x in legs.get(rid, []) if isinstance(x, int)]
    NT.append([who, ei[event], S[season], yr, disp, meet, division, rel_row.get(rid, -1), 'C' if honor == 'National champion' else 'P' if honor == 'Penn Relays champion' else 'A', place])
# state honors: [athlete indexes, event, season, year, mark, official mark, 'R'|'F'|'D', relay row index or -1, as of]
SH = []
for honor, event, season, yr, disp, official, aid, name, grad, g, rid, as_of in q("""
        SELECT s.honor, s.event, s.season, s.year, s.mark_display, s.official_mark, a.athlete_id, a.athlete, a.grad_year, a.gender, s.relay_performance_id, s.as_of
        FROM v_state_honors s LEFT JOIN v_athletes a ON a.athlete_id = s.athlete_id ORDER BY s.meet_date"""):
    who = [aidx(aid, name, grad, g)] if rid is None else [x for x in legs.get(rid, []) if isinstance(x, int)]
    SH.append([who, ei[event], S[season], yr, disp, official or '', {'State record': 'R', 'Former state record': 'F'}.get(honor, 'D'),
               rel_row.get(rid, -1), as_of or ''])
data = dict(E=E, A=A, M=M, B=B, R=R, P=P, TT=TT, NT=NT, SH=SH,
            meta=dict(performances=q("SELECT COUNT(*) FROM performances")[0][0], relays=q("SELECT COUNT(*) FROM relay_performances")[0][0],
                      athletes=q("SELECT COUNT(DISTINCT athlete_id) FROM performances")[0][0], meets=q("SELECT COUNT(*) FROM meets")[0][0],
                      first=q("SELECT MIN(meet_date) FROM meets")[0][0], last=q("SELECT MAX(meet_date) FROM meets")[0][0]))
json.dump(data, open(out, 'w'), separators=(',', ':'))
print({k: len(v) for k, v in data.items() if isinstance(v, list)}, data['meta'])
