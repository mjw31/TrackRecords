"""All-time lists page of the Tatnall dashboard (run the app with: streamlit run app.py)."""
from datetime import date
from pathlib import Path
import sqlite3

import altair as alt
import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).with_name("Tatnall State Titles.db")
GOLD, GOLD2, IVORY, MUTED = "#d4af37", "#f0cf6a", "#f4efe3", "#a9a08b"
GRADES = {"High school (9-12)": "hs", "Seniors": 12, "Juniors": 11, "Sophomores": 10, "Freshmen": 9, "8th grade": 8, "7th grade": 7}
GRADE_SHORT = {12: "Sr", 11: "Jr", 10: "So", 9: "Fr", 8: "8th", 7: "7th", 6: "6th", 5: "5th"}
MERGED = {"1500m", "1600m", "3000m", "3200m"}          # always folded into Mile / 2 Mile
EVENT_ORDER = ['55m', '60m', '100m', '200m', '300m', '400m', '500m', '600m', '800m', '1000m', '1500m', '1600m', 'Mile', '3000m',
               '3200m', '2 Mile', '5000m', '55m Hurdles', '60m Hurdles', '100m Hurdles', '110m Hurdles', '300m Hurdles',
               '400m Hurdles', 'High Jump', 'Long Jump', 'Triple Jump', 'Pole Vault', 'Shot Put', 'Discus', 'Javelin',
               '4x100m Relay', '4x200m Relay', '4x400m Relay', '4x800m Relay', '4x1600m Relay', '4xMile Relay',
               'Sprint Medley Relay', 'Distance Medley Relay', 'Swedish Medley Relay', 'Shuttle Hurdle Relay']


def connect():
    return sqlite3.connect(DB_PATH.resolve().as_uri() + "?mode=ro", uri=True)


@st.cache_data
def load():
    with connect() as con:
        bests = pd.read_sql_query(
            """SELECT athlete_id, athlete, gender, grad_year, grade, event, event_category, measure, season, rank_mark,
                      mark_display, year, meet, meet_date, converted, converted_from
               FROM v_bests_by_grade""", con)
        prog_all = pd.read_sql_query(
            """SELECT athlete, gender, grade, event, measure, season, rank_mark, mark_display, meet_date, meet, converted_from
               FROM v_record_progression""", con)
        relays = pd.read_sql_query(
            """SELECT relay_performance_id, gender, event, season, rank_mark, mark_display, year, meet, runners
               FROM v_relay_performances""", con)
        legs = pd.read_sql_query(
            """SELECT relay_performance_id, leg, athlete_id FROM relay_performance_legs WHERE athlete_id IS NOT NULL""", con)
        titles = pd.read_sql_query(
            """SELECT c.athlete_id, e.name AS event, s.name AS season, c.year_won AS year, 'Individual' AS kind
               FROM championships c JOIN events e USING(event_id) JOIN seasons s USING(season_id)
               UNION ALL
               SELECT l.athlete_id, e.name, s.name, t.year_won, 'Relay'
               FROM relay_legs l JOIN relay_titles t USING(relay_title_id) JOIN events e USING(event_id)
               JOIN seasons s USING(season_id)""", con)
        people = pd.read_sql_query("SELECT athlete_id, athlete, gender, grad_year FROM v_athletes", con)
        honors = pd.read_sql_query(
            """SELECT h.honor, h.place, h.division, h.year, h.meet, h.event, h.mark_display,
                      COALESCE(h.athlete_id, l.athlete_id) AS athlete_id
               FROM v_national_honors h
               LEFT JOIN relay_performance_legs l ON l.relay_performance_id = h.relay_performance_id""", con)
        state_hon = pd.read_sql_query(
            """SELECT h.honor, h.season, h.event, h.year, COALESCE(h.official_mark, h.mark_display) AS mark, h.as_of,
                      COALESCE(h.athlete_id, l.athlete_id) AS athlete_id
               FROM v_state_honors h
               LEFT JOIN relay_performance_legs l ON l.relay_performance_id = h.relay_performance_id""", con)
        meta = pd.read_sql_query(
            """SELECT (SELECT COUNT(*) FROM performances) AS performances, (SELECT COUNT(*) FROM relay_performances) AS relays,
                      (SELECT COUNT(DISTINCT athlete_id) FROM performances) AS athletes, (SELECT COUNT(*) FROM meets) AS meets,
                      (SELECT MIN(meet_date) FROM meets) AS first, (SELECT MAX(meet_date) FROM meets) AS last""", con).iloc[0]
    prog_all["meet_date"] = pd.to_datetime(prog_all["meet_date"])
    return bests, prog_all, relays, legs, titles, people, honors, state_hon, meta


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def fmt(v, measure):
    if measure == "distance":
        ft = int(v // 12)
        return f"{ft}-{v - 12 * ft:05.2f}"
    if v >= 60:
        m = int(v // 60)
        return f"{m}:{v - 60 * m:05.2f}"
    return f"{v:.2f}"


def best_per_athlete(df, measure):
    df = df.sort_values("rank_mark", ascending=(measure == "time"))
    return df.drop_duplicates("athlete_id", keep="first")


def with_rank(df, measure):
    df = df.copy()
    df.insert(0, "#", df["rank_mark"].rank(method="min", ascending=(measure == "time")).astype(int))
    return df


def mark_label(row):
    star = "*" if row["converted"] and not row["converted_from"] else ""
    src = f" (from {row['converted_from']})" if row["converted_from"] else ""
    return f"{row['mark_display']}{star}{src}"


if not DB_PATH.exists():
    st.error(f'Database not found. Put "{DB_PATH.name}" in the same folder as app.py.')
    st.stop()

bests, prog_all, relays, legs, titles, people, honors, state_hon, meta = load()
bests = bests[~bests["event"].isin(MERGED)]

# ---------------------------------------------------------------- filters
with st.sidebar:
    st.header("All-time lists")
    gender = st.radio("Team", ["Girls", "Boys"], horizontal=True)
    season = st.radio("Season", ["Outdoor", "Indoor"], horizontal=True)
    st.caption("The mile and 2 mile lists convert every 1500m/1600m to a full mile and every 3000m/3200m to two miles "
               "(×1.0058 from 1600m/3200m, ×1.0729 from 1500m/3000m). Hand times rank as electronic: +0.24s up to "
               "300m, +0.14s from 400m.")

pool = bests[(bests["gender"] == gender) & (bests["season"] == season)]
rel_pool = relays[(relays["gender"] == gender) & (relays["season"] == season)]
events_here = set(pool.loc[pool["grade"].between(9, 12), "event"]) | set(rel_pool["event"])
events = [e for e in EVENT_ORDER if e in events_here]

st.title(f"{gender} {season.lower()} all-time lists")
st.caption(f"{meta['performances']:,} performances by {meta['athletes']:,} athletes at {meta['meets']:,} meets, "
           f"{str(meta['first'])[:4]}–{str(meta['last'])[:4]}, plus {meta['relays']:,} relays.")

if not events:
    st.info("No marks for this selection.")
    st.stop()


def relay_best_per_year(ev):
    r = rel_pool[rel_pool["event"] == ev].sort_values("rank_mark")
    return r.drop_duplicates("year", keep="first")


# ---------------------------------------------------------------- record board
records = []
for ev in events:
    if ev.endswith("Relay"):
        r = relay_best_per_year(ev)
        if not r.empty:
            top = r.iloc[0]
            records.append({"Event": ev, "Record": top["mark_display"], "Held by": top["runners"] or "Runners not recorded",
                            "Year": top["year"], "Meet": top["meet"]})
        continue
    x = pool[(pool["event"] == ev) & pool["grade"].between(9, 12)]
    if x.empty:
        continue
    top = best_per_athlete(x, x["measure"].iloc[0]).iloc[0]
    records.append({"Event": ev, "Record": mark_label(top), "Held by": top["athlete"],
                    "Year": top["year"], "Meet": top["meet"]})
st.subheader("School records")
st.dataframe(pd.DataFrame(records), hide_index=True, use_container_width=True,
             column_config={"Year": st.column_config.NumberColumn(format="%d")})

# ---------------------------------------------------------------- one event
default_ev = "Mile"
event = st.selectbox("Event", events, index=events.index(default_ev) if default_ev in events else 0)
tab_list, tab_prog, tab_athlete = st.tabs(["All-time list", "Record progression", "Athlete summary"])

with tab_list:
    if event.endswith("Relay"):
        r = relay_best_per_year(event)
        st.subheader(f"{gender} {event}: best each year")
        n = st.select_slider("Show", options=[10, 25, 50, "All"], value=10, key="relay_n")
        r = r if n == "All" else r.head(n)
        r = r.assign(**{"#": r["rank_mark"].rank(method="min").astype(int)})
        st.dataframe(r[["#", "mark_display", "runners", "year", "meet"]].rename(columns={
            "mark_display": "Mark", "runners": "Runners", "year": "Year", "meet": "Meet"}),
            hide_index=True, use_container_width=True, column_config={"Year": st.column_config.NumberColumn(format="%d")})
    else:
        c1, c2, c3 = st.columns(3)
        which = c1.selectbox("List", list(GRADES))
        ev_rows = pool[pool["event"] == event]
        measure = ev_rows["measure"].iloc[0]
        classes = sorted(ev_rows["grad_year"].dropna().astype(int).unique().tolist(), reverse=True)
        cls = c2.selectbox("Class of", ["Any"] + classes)
        n = c3.select_slider("Show", options=[10, 25, 50, "All"], value=10)
        g = GRADES[which]
        x = ev_rows[ev_rows["grade"].between(9, 12)] if g == "hs" else ev_rows[ev_rows["grade"] == g]
        if cls != "Any":
            x = x[x["grad_year"] == cls]
        x = with_rank(best_per_athlete(x, measure), measure)
        total = len(x)
        x = x if n == "All" else x.head(n)
        st.subheader(f"{gender} {season.lower()} {event}: {'all-time' if g == 'hs' else which.lower() + ' list'}"
                     + (f" · Class of {cls}" if cls != "Any" else ""))
        if x.empty:
            st.info("No marks for this list.")
        else:
            out = x.assign(Mark=x.apply(mark_label, axis=1), Grade=x["grade"].map(GRADE_SHORT))
            st.dataframe(out[["#", "athlete", "grad_year", "Mark", "Grade", "year", "meet"]].rename(columns={
                "athlete": "Athlete", "grad_year": "Class", "year": "Year", "meet": "Meet"}),
                hide_index=True, use_container_width=True,
                column_config={"Class": st.column_config.NumberColumn(format="%d"),
                               "Year": st.column_config.NumberColumn(format="%d")})
            if total > len(x):
                st.caption(f"{total} athletes on this list; showing {len(x)}.")
            st.download_button("Download this list (CSV)", out.drop(columns=["athlete_id"]).to_csv(index=False).encode("utf-8"),
                               file_name=f"tatnall_{gender}_{season}_{event}_{g}.csv".replace(" ", "_").lower(), mime="text/csv")

with tab_prog:
    if event.endswith("Relay"):
        r = relay_best_per_year(event).dropna(subset=["year"]).sort_values("year")
        steps, best = [], None
        for row in r.itertuples():
            if best is None or row.rank_mark < best:
                best = row.rank_mark
                steps.append({"meet_date": pd.Timestamp(int(row.year), 6, 1), "rank_mark": row.rank_mark,
                              "mark_display": row.mark_display, "athlete": row.runners or "Runners not recorded",
                              "meet": row.meet, "converted_from": None, "grade": None})
        prog = pd.DataFrame(steps)
        measure = "time"
    else:
        prog = prog_all[(prog_all["event"] == event) & (prog_all["gender"] == gender) & (prog_all["season"] == season)].copy()
        measure = prog["measure"].iloc[0] if not prog.empty else "time"
    if prog.empty:
        st.info("No dated marks for this event.")
    else:
        st.subheader(f"{event} record progression")
        st.caption(f"The record has been broken {plural(len(prog) - 1, 'time')} since the first dated mark in "
                   f"{prog['meet_date'].iloc[0].year}.")
        # One even step per record break, so no segment is vertical; the x labels show the year of each break.
        prog = prog.reset_index(drop=True)
        prog["break_no"] = range(len(prog))
        prog["year_label"] = prog["meet_date"].dt.year.astype(str)
        tail = prog.tail(1).assign(break_no=len(prog) - 1 + 0.35)
        line = pd.concat([prog, tail], ignore_index=True)
        label_expr = ("floor(datum.value / 12) + '-' + format(datum.value % 12, '05.2f')" if measure == "distance" else
                      "datum.value >= 60 ? floor(datum.value / 60) + ':' + format(datum.value % 60, '05.2f') "
                      ": format(datum.value, '.2f')")
        years = dict(zip(prog["break_no"], prog["year_label"]))
        shown, last = [], None
        for i, yr in years.items():
            if yr != last: shown.append(i)
            last = yr
        step = max(1, len(shown) // 10)
        shown = shown[::step]
        x_expr = " : ".join(f"datum.value == {i} ? '{years[i]}'" for i in shown) + " : ''"
        x = alt.X("break_no:Q", title=None, scale=alt.Scale(domain=[0, len(prog) - 1 + 0.35], nice=False),
                  axis=alt.Axis(values=shown, labelExpr=x_expr, grid=False))
        y = alt.Y("rank_mark:Q", title=None, scale=alt.Scale(zero=False, reverse=(measure == "time")),
                  axis=alt.Axis(labelExpr=label_expr))
        base = alt.Chart(line).encode(x=x, y=y, order="break_no:Q")
        chart = (base.mark_line(color=GOLD, strokeWidth=3)
                 + alt.Chart(prog).mark_point(filled=True, size=70, color=GOLD2).encode(
                     x=x, y=y,
                     tooltip=[alt.Tooltip("mark_display:N", title="Mark"), alt.Tooltip("athlete:N", title="Athlete"),
                              alt.Tooltip("converted_from:N", title="Converted from"),
                              alt.Tooltip("meet_date:T", title="Date"), alt.Tooltip("meet:N", title="Meet")]))
        st.altair_chart(chart.properties(height=340), use_container_width=True)
        table = prog.iloc[::-1].assign(Date=prog.iloc[::-1]["meet_date"].dt.strftime("%Y-%m-%d"),
                                       Mark=prog.iloc[::-1].apply(lambda r: r["mark_display"] + (f" (from {r['converted_from']})" if r.get("converted_from") else ""), axis=1))
        st.dataframe(table[["Mark", "athlete", "Date", "meet"]].rename(columns={"athlete": "Athlete", "meet": "Meet"}),
                     hide_index=True, use_container_width=True)

with tab_athlete:
    active = set(bests["athlete_id"]) | set(titles["athlete_id"]) | set(legs["athlete_id"])
    roster = people[(people["gender"] == gender) & people["athlete_id"].isin(active)]
    roster = roster.assign(last=roster["athlete"].str.split().str[-1]).sort_values(["last", "athlete"])
    labels = {r.athlete_id: f"{r.athlete}" + ("" if pd.isna(r.grad_year) else f" ('{str(int(r.grad_year))[2:]})")
              for r in roster.itertuples()}
    ids = list(labels)
    asked = st.query_params.get("athlete")
    start_at = ids.index(int(asked)) if asked and asked.isdigit() and int(asked) in labels else 0
    who = st.selectbox("Athlete", ids, index=start_at, format_func=labels.get)
    person = people[people["athlete_id"] == who].iloc[0]
    mine = bests[bests["athlete_id"] == who]
    my_titles = titles[titles["athlete_id"] == who].sort_values(["year", "season"])
    my_relays = relays[relays["relay_performance_id"].isin(legs.loc[legs["athlete_id"] == who, "relay_performance_id"])]

    rows = []
    for (ev, sea), grp in mine.groupby(["event", "season"]):
        m = grp["measure"].iloc[0]
        top = best_per_athlete(grp, m).iloc[0]
        hs_list = bests[(bests["event"] == ev) & (bests["season"] == sea) & (bests["gender"] == person["gender"])
                        & bests["grade"].between(9, 12)]
        ranked = best_per_athlete(hs_list, m).reset_index(drop=True)
        pos = ranked.index[ranked["athlete_id"] == who]
        rank = int(pos[0]) + 1 if len(pos) else None
        hs_top = ranked.iloc[pos[0]] if len(pos) else top
        row = {"Event": ev, "Season": sea, "Best": mark_label(hs_top),
               "All-time": f"#{rank} of {len(ranked)}" if rank else "middle school only", "rank": rank or 10**6,
               "Year": hs_top["year"]}
        for g in (9, 10, 11, 12):
            gg = grp[grp["grade"] == g]
            row[GRADE_SHORT[g]] = mark_label(best_per_athlete(gg, m).iloc[0]) if not gg.empty else "–"
        rows.append(row)
    pbs = pd.DataFrame(rows)

    st.subheader(person["athlete"])
    span = mine["year"].dropna()
    st.caption(f"{person['gender']}" + ("" if pd.isna(person["grad_year"]) else f" · Class of {int(person['grad_year'])}")
               + (f" · competed {int(span.min())}–{int(span.max())}" if not span.empty else ""))
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("State titles", len(my_titles))
    c2.metric("School records held", int((pbs["rank"] == 1).sum()) if not pbs.empty else 0)
    c3.metric("All-time top-10 marks", int((pbs["rank"] <= 10).sum()) if not pbs.empty else 0)
    c4.metric("Relay events", my_relays["event"].nunique())

    my_hon = honors[honors["athlete_id"] == who].sort_values("year")
    if not my_hon.empty:
        st.markdown("**National honors** (★ national champion; All-American = top-6 championship finish at New Balance or Nike Nationals)")
        st.dataframe(my_hon.assign(Honor=my_hon["honor"].map({"National champion": "★ National champion", "All-American": "All-American"}))[
            ["Honor", "place", "year", "meet", "event", "mark_display", "division"]].rename(columns={
            "place": "Place", "year": "Year", "meet": "Meet", "event": "Event", "mark_display": "Mark", "division": "Division"}),
            hide_index=True, use_container_width=True, column_config={"Year": st.column_config.NumberColumn(format="%d")})
    my_sh = state_hon[state_hon["athlete_id"] == who].sort_values("year")
    if not my_sh.empty:
        st.markdown("**Delaware records** (state record from the DIAA lists; Delaware all-time #1 per published sources)")
        st.dataframe(my_sh[["honor", "season", "event", "mark", "year", "as_of"]].rename(columns={
            "honor": "Honor", "season": "Season", "event": "Event", "mark": "Mark", "year": "Year", "as_of": "Note"}),
            hide_index=True, use_container_width=True, column_config={"Year": st.column_config.NumberColumn(format="%d")})
    if not my_titles.empty:
        st.markdown("**State titles**")
        st.dataframe(my_titles[["year", "season", "event", "kind"]].rename(columns={
            "year": "Year", "season": "Season", "event": "Event", "kind": "Type"}),
            hide_index=True, use_container_width=True, column_config={"Year": st.column_config.NumberColumn(format="%d")})
    if not pbs.empty:
        st.markdown("**Personal bests and best by grade**")
        pbs["order"] = pbs["Event"].map({e: i for i, e in enumerate(EVENT_ORDER)})
        st.dataframe(pbs.sort_values(["order", "Season"]).drop(columns=["order", "rank"]), hide_index=True,
                     use_container_width=True, column_config={"Year": st.column_config.NumberColumn(format="%d")})
    if not my_relays.empty:
        st.markdown("**Relays (best per event and season)**")
        rb = my_relays.sort_values("rank_mark").drop_duplicates(["event", "season"])
        rb = rb.assign(order=rb["event"].map({e: i for i, e in enumerate(EVENT_ORDER)})).sort_values(["order", "season"])
        st.dataframe(rb[["event", "season", "mark_display", "runners", "year", "meet"]].rename(columns={
            "event": "Relay", "season": "Season", "mark_display": "Mark", "runners": "Team", "year": "Year", "meet": "Meet"}),
            hide_index=True, use_container_width=True, column_config={"Year": st.column_config.NumberColumn(format="%d")})
    if pbs.empty and my_titles.empty and my_relays.empty:
        st.info("No marks recorded.")

st.caption("Source: Tatnall track & field results database export. Cross country results are not included yet.")
