import sqlite3, json
c=sqlite3.connect('out/Tatnall State Titles.db')
A=c.execute("SELECT athlete_id, athlete, grad_year, gender FROM v_athletes WHERE athlete_id IN (SELECT athlete_id FROM championships UNION SELECT athlete_id FROM relay_legs) ORDER BY athlete_id").fetchall()
E=c.execute("SELECT e.event_id, e.name, ec.name FROM events e JOIN event_categories ec USING(category_id) ORDER BY e.event_id").fetchall()
S=c.execute("SELECT season_id, code FROM seasons ORDER BY sort_order").fetchall()
ai={r[0]:i for i,r in enumerate(A)}; ei={r[0]:i for i,r in enumerate(E)}; si={r[0]:i for i,r in enumerate(S)}
T=[[ai[a],ei[e],si[x],y] for a,e,x,y in c.execute("SELECT athlete_id,event_id,season_id,year_won FROM championships ORDER BY championship_id")]
R=[]
for rid,e,x,g,y,mark,note in c.execute("SELECT relay_title_id,event_id,season_id,gender,year_won,mark,note FROM relay_titles ORDER BY relay_title_id").fetchall():
    legs=[ai[a] for (a,) in c.execute("SELECT athlete_id FROM relay_legs WHERE relay_title_id=? ORDER BY leg",(rid,))]
    R.append([ei[e],si[x],g,y,legs,mark,note])
data={"A":[[n,gy,g,i] for i,n,gy,g in A],"E":[[n,cat] for _,n,cat in E],"S":[x for _,x in S],"T":T,"R":R}
open('site/data.json','w').write(json.dumps(data,separators=(',',':')))
html=open('site/template.html').read()
assert '/*DATA*/null' in html and 'v_all_titles\\nWHERE year_won = 2011' in html
open('site/index.html','w').write(html.replace('/*DATA*/null',open('site/data.json').read()))
print(len(T),len(R),len(A))
