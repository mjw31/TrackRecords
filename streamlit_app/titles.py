"""State titles page of the Tatnall dashboard (run the app with: streamlit run app.py)."""
from pathlib import Path
import html
import sqlite3

import altair as alt
import pandas as pd
import streamlit as st

DB_PATH = Path(__file__).with_name("Tatnall State Titles.db")
SEASONS = ["XC", "Indoor", "Outdoor"]
SEASON_NAMES = {"XC": "Cross country", "Indoor": "Indoor", "Outdoor": "Outdoor"}
SEASON_COLORS = ["#8a6d16", "#e9dcb4", "#d4af37"]   # XC bronze, indoor pale gold, outdoor gold
CATEGORY_COLORS = {"Cross Country": "#8a6d16", "Distance": "#d4af37", "Sprints": "#f0cf6a", "Hurdles": "#b8962e",
                   "Jumps": "#e9dcb4", "Throws": "#9c917a", "Relays": "#c7a24a"}


T5_CSS = """<style>
.t5cat{margin:22px 0 10px;font-weight:800;font-size:1.3rem;color:#d4af37}
.t5grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,19em),1fr));gap:14px}
.t5{background:#17150f;border:1px solid #3a3424;border-top:4px solid #8a6d16;border-radius:10px;overflow:hidden}
.t5h{display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid #3a3424;padding:0 14px;min-height:56px}
.t5h span{font-weight:800;font-size:1.35rem;color:#f0cf6a}.t5h em{font-style:normal;color:#9c917a;font-size:.9rem}
.t5 ol{list-style:none;margin:0;padding:0}
.t5 li{display:grid;grid-template-columns:2em minmax(0,1fr) auto;align-items:center;gap:6px;margin:0;padding:6px 14px 6px 8px;border-bottom:1px solid #3a3424;min-height:54px}
.t5 li:last-child{border-bottom:0}.t5 li.first{background:linear-gradient(90deg,rgba(212,175,55,.16),transparent 75%)}
.t5 .k{text-align:center;font-weight:800;font-size:1.15rem;color:#9c917a}.t5 li.first .k,.t5 li.first .m{color:#f0cf6a}
.t5 .w b{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.t5 .w span{display:block;color:#9c917a;font-size:.82rem}
.t5 .m{font-weight:800;font-size:1.6rem;font-variant-numeric:tabular-nums}
</style>"""


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


# ---------------------------------------------------------------- data
def connect():
    """Open the database read-only (works with spaces in the path and on Windows)."""
    return sqlite3.connect(DB_PATH.resolve().as_uri() + "?mode=ro", uri=True)


@st.cache_data
def load():
    with connect() as con:
        titles = pd.read_sql_query("""
            SELECT 'I' || c.championship_id AS title_id, 'Individual' AS title_type, c.year_won, s.code AS season,
                   a.gender, e.name AS event, ec.name AS category, a.athlete AS who, NULL AS mark, NULL AS note
            FROM championships c
            JOIN v_athletes a        ON a.athlete_id = c.athlete_id
            JOIN events e            ON e.event_id = c.event_id
            JOIN event_categories ec ON ec.category_id = e.category_id
            JOIN seasons s           ON s.season_id = c.season_id
            UNION ALL
            SELECT 'R' || relay_title_id, 'Relay', year_won, season, gender, event, 'Relays',
                   COALESCE(runners, 'Runners not recorded'), mark, note
            FROM v_relay_titles""", con)
        credits = pd.read_sql_query("""
            SELECT 'I' || championship_id AS title_id, athlete_id, NULL AS leg FROM championships
            UNION ALL
            SELECT 'R' || relay_title_id, athlete_id, leg FROM relay_legs""", con)
        athletes = pd.read_sql_query("SELECT athlete_id, athlete, grad_year, gender FROM v_athletes", con)
    titles["year_won"] = titles["year_won"].astype(int)
    athletes["grad_year"] = athletes["grad_year"].astype("Int64")
    return titles, credits, athletes


if not DB_PATH.exists():
    st.error(f'Database not found. Put "{DB_PATH.name}" in the same folder as app.py.')
    st.stop()

titles_all, credits_all, athletes = load()

# ---------------------------------------------------------------- filters
VIEWS = ["Top 5 by event", "Most titles", "By year", "By event", "Athlete heat sheet", "Relay titles", "Data & export", "SQL"]
if st.session_state.get("titles_view") not in VIEWS:
    st.session_state["titles_view"] = VIEWS[0]
main, rail = st.columns([5, 1.25], gap="medium")
with rail:
    st.markdown("**VIEWS**")
    for name in VIEWS:
        if st.button(name, key=f"view_{name}", width="stretch",
                     type="primary" if st.session_state["titles_view"] == name else "secondary"):
            st.session_state["titles_view"] = name
            st.rerun()
view = st.session_state["titles_view"]
main.__enter__()          # everything below is drawn in the wide left column

# Touch filters across the top of the page (no sidebar): tap to switch, tap again to clear.
y_min, y_max = int(titles_all["year_won"].min()), int(titles_all["year_won"].max())
f1, f2, f3 = st.columns([3, 2, 3])
title_type = f1.segmented_control("Titles", ["All titles", "Individual", "Relays"], default="All titles") or "All titles"
genders = f2.pills("Team", ["Girls", "Boys"], selection_mode="multi", default=["Girls", "Boys"]) or ["Girls", "Boys"]
seasons = f3.pills("Season", SEASONS, selection_mode="multi", default=SEASONS, format_func=SEASON_NAMES.get) or SEASONS
years = st.slider("Years won", y_min, y_max, (y_min, y_max))

mask = (titles_all["gender"].isin(genders) & titles_all["season"].isin(seasons)
        & titles_all["year_won"].between(years[0], years[1]))
if title_type == "Individual":
    mask &= titles_all["title_type"].eq("Individual")
elif title_type == "Relays":
    mask &= titles_all["title_type"].eq("Relay")
titles = titles_all[mask].copy()

credited = (credits_all[credits_all["title_id"].isin(titles["title_id"])]
            .merge(titles[["title_id", "title_type", "season", "event", "category", "year_won"]], on="title_id")
            .merge(athletes, on="athlete_id"))


def athlete_totals(cr: pd.DataFrame) -> pd.DataFrame:
    if cr.empty:
        return pd.DataFrame(columns=["athlete_id", "athlete", "gender", "grad_year", *SEASONS, "relay", "total"])
    by_season = cr.pivot_table(index="athlete_id", columns="season", values="title_id", aggfunc="count", fill_value=0)
    by_season = by_season.reindex(columns=SEASONS, fill_value=0)
    relay = cr[cr["title_type"] == "Relay"].groupby("athlete_id").size().rename("relay")
    out = (athletes.set_index("athlete_id").join(by_season, how="inner").join(relay).fillna({"relay": 0}))
    out["relay"] = out["relay"].astype(int)
    out["total"] = out[SEASONS].sum(axis=1)
    return out.reset_index().sort_values(["total", "grad_year", "athlete"], ascending=[False, True, True])


totals = athlete_totals(credited)

# ---------------------------------------------------------------- header
n_rel = int((titles["title_type"] == "Relay").sum())
headline = plural(len(titles), "state title") + (f", {n_rel} of them relays" if title_type == "All titles" and n_rel else "")
st.title(headline)
st.caption("Every Delaware state championship won by a Tatnall athlete: cross country, indoor and outdoor track.")

if titles.empty:
    st.info("No titles match these filters.")
    st.stop()

by_year = titles.groupby("year_won").size()
top = totals.iloc[0] if not totals.empty else None
c1, c2, c3, c4 = st.columns(4)
c1.metric("State titles", len(titles), help=f"{len(titles) - n_rel} individual, {n_rel} relay")
c2.metric("Athletes credited", len(totals))
c3.metric("Most by one athlete", int(top["total"]) if top is not None else 0,
          help=str(top["athlete"]) if top is not None else None)
if top is not None:
    c3.caption(str(top["athlete"]))
c4.metric("Biggest single year", int(by_year.max()))
c4.caption(str(int(by_year.idxmax())))

split = titles.groupby("gender").size().reindex(["Girls", "Boys"], fill_value=0).reset_index(name="titles")
st.altair_chart(
    alt.Chart(split).mark_bar(height=26).encode(
        x=alt.X("titles:Q", stack="normalize", axis=None),
        color=alt.Color("gender:N", scale=alt.Scale(domain=["Girls", "Boys"], range=["#d4af37", "#5a5242"]),
                        legend=alt.Legend(orient="right", title=None)),
        tooltip=["gender", "titles"],
    ).properties(height=40, title=f"Girls {split.loc[0, 'titles']} · Boys {split.loc[1, 'titles']}"),
    width='stretch',
)

if view == "Top 5 by event":
    # Home: a leaderboard card for every individual event, the five athletes with the most state titles in it.
    ind = credited[credited["title_type"] == "Individual"]
    cards = []
    order = (ind.groupby(["category", "event"]).size().reset_index(name="n")
             .sort_values(["category", "n"], ascending=[True, False]))
    for cat, grp in order.groupby("category", sort=False):
        cards.append(f'<div class="t5cat">{html.escape(cat)}</div><div class="t5grid">')
        for ev in grp["event"]:
            e = ind[ind["event"] == ev]
            top5 = (e.groupby(["athlete_id", "athlete", "grad_year"], dropna=False)
                    .agg(n=("title_id", "count"), first=("year_won", "min"), last=("year_won", "max")).reset_index()
                    .sort_values(["n", "last", "athlete"], ascending=[False, False, True]).head(5))
            rows, prev, rank = [], None, 0
            for i, r in enumerate(top5.itertuples(), 1):
                if r.n != prev:
                    rank, prev = i, r.n
                cls = f"'{int(r.grad_year) % 100:02d} · " if pd.notna(r.grad_year) else ""
                yrs = str(int(r.first)) if r.first == r.last else f"{int(r.first)}–{int(r.last)}"
                rows.append(f'<li class="{"first" if i == 1 else ""}"><span class="k">{rank}</span><span class="w"><b>{html.escape(r.athlete)}</b>'
                            f'<span>{cls}{yrs}</span></span><span class="m">{int(r.n)}</span></li>')
            cards.append(f'<section class="t5"><div class="t5h"><span>{html.escape(ev)}</span><em>{plural(len(e), "title")}</em></div>'
                         f'<ol>{"".join(rows)}</ol></section>')
        cards.append("</div>")
    st.markdown(T5_CSS + "".join(cards), unsafe_allow_html=True)
    st.caption("State titles won in each event; ties share a rank. Relay titles have their own view on the right.")

# ---------------------------------------------------------------- leaderboard
if view == "Most titles":
    n = st.slider("Athletes shown", 5, len(totals), min(15, len(totals))) if len(totals) > 5 else len(totals)
    board = totals.head(n)
    long = board.melt(id_vars=["athlete", "total", "relay"], value_vars=SEASONS, var_name="season", value_name="titles")
    long = long[long["titles"] > 0]
    order = board["athlete"].tolist()
    bars = alt.Chart(long).mark_bar().encode(
        y=alt.Y("athlete:N", sort=order, title=None),
        x=alt.X("titles:Q", title="State titles"),
        color=alt.Color("season:N", scale=alt.Scale(domain=SEASONS, range=SEASON_COLORS), title="Season"),
        order=alt.Order("season_order:Q"),
        tooltip=["athlete", "season", "titles", alt.Tooltip("total:Q", title="total"), alt.Tooltip("relay:Q", title="relay legs")],
    ).transform_calculate(season_order="indexof(['XC','Indoor','Outdoor'], datum.season)")
    labels = alt.Chart(board).mark_text(align="left", dx=4, fontWeight="bold").encode(
        y=alt.Y("athlete:N", sort=order), x="total:Q", text="total:Q")
    st.altair_chart((bars + labels).properties(height=max(220, 26 * len(board))), width='stretch')
    st.dataframe(
        board[["athlete", "gender", "grad_year", *SEASONS, "relay", "total"]].rename(columns={
            "athlete": "Athlete", "gender": "Gender", "grad_year": "Class", "XC": "XC", "relay": "Relay legs", "total": "Total"}),
        hide_index=True, width='stretch')

# ---------------------------------------------------------------- by year
if view == "By year":
    yc = titles.groupby(["year_won", "season"]).size().reset_index(name="titles")
    st.subheader(f"{int(by_year.idxmax())} was the biggest year, with {plural(int(by_year.max()), 'title')}")
    st.altair_chart(alt.Chart(yc).mark_bar().encode(
        x=alt.X("year_won:O", title=None),
        y=alt.Y("titles:Q", title="Titles"),
        color=alt.Color("season:N", scale=alt.Scale(domain=SEASONS, range=SEASON_COLORS), title="Season"),
        tooltip=["year_won", "season", "titles"],
    ).properties(height=320), width='stretch')
    year_options = sorted(titles["year_won"].unique().tolist())
    pick = st.selectbox("Champions in", year_options, index=year_options.index(int(by_year.idxmax())))
    yr = titles[titles["year_won"] == pick].sort_values(["season", "title_type", "event"])
    st.dataframe(yr[["season", "title_type", "event", "who", "gender"]].rename(columns={
        "season": "Season", "title_type": "Type", "event": "Event", "who": "Athlete or relay team", "gender": "Gender"}),
        hide_index=True, width='stretch')

# ---------------------------------------------------------------- by event
if view == "By event":
    ec = titles.groupby(["event", "category"]).size().reset_index(name="titles").sort_values("titles", ascending=False)
    st.subheader(f"{ec.iloc[0]['event']} leads with {plural(int(ec.iloc[0]['titles']), 'title')}")
    st.altair_chart(alt.Chart(ec).mark_bar().encode(
        y=alt.Y("event:N", sort="-x", title=None),
        x=alt.X("titles:Q", title="Titles"),
        color=alt.Color("category:N", scale=alt.Scale(domain=list(CATEGORY_COLORS), range=list(CATEGORY_COLORS.values())),
                        title="Event group"),
        tooltip=["event", "category", "titles"],
    ).properties(height=max(220, 24 * len(ec))), width='stretch')
    ev = st.selectbox("Champions in", ec["event"].tolist())
    sel = titles[titles["event"] == ev].sort_values(["year_won", "season"])
    st.dataframe(sel[["year_won", "season", "gender", "who", "mark", "note"]].rename(columns={
        "year_won": "Year", "season": "Season", "gender": "Gender", "who": "Athlete or relay team", "mark": "Mark", "note": "Note"}),
        hide_index=True, width='stretch')

# ---------------------------------------------------------------- heat sheet
if view == "Athlete heat sheet":
    people = credits_all.merge(athletes, on="athlete_id")[["athlete_id", "athlete", "grad_year", "gender"]].drop_duplicates()
    people = people.assign(last=people["athlete"].str.split().str[-1]).sort_values(["last", "athlete"])
    labels_by_id = {r.athlete_id: f"{r.athlete} ({'' if pd.isna(r.grad_year) else str(r.grad_year) + ', '}{r.gender})"
                    for r in people.itertuples()}
    default_id = int(totals.iloc[0]["athlete_id"]) if not totals.empty else int(people.iloc[0]["athlete_id"])
    ids = list(labels_by_id)
    who_id = st.selectbox("Athlete", ids, index=ids.index(default_id), format_func=labels_by_id.get)
    mine_ids = credits_all.loc[credits_all["athlete_id"] == who_id, "title_id"]
    mine = titles_all[titles_all["title_id"].isin(mine_ids)].sort_values(["year_won", "season"])
    person = athletes.set_index("athlete_id").loc[who_id]
    grad = "Class not recorded" if pd.isna(person["grad_year"]) else f"Class of {person['grad_year']}"
    st.subheader(person["athlete"])
    st.caption(f"{person['gender']} · {grad} · {plural(len(mine), 'state title')} (every title, ignoring the filters at the top)")
    m1, m2, m3, m4 = st.columns(4)
    for col, s in zip((m1, m2, m3), SEASONS):
        col.metric(SEASON_NAMES[s], int((mine["season"] == s).sum()))
    m4.metric("Relay titles", int((mine["title_type"] == "Relay").sum()))
    grid = (mine.groupby(["year_won", "season"])["event"].apply(lambda s: ", ".join(s))
                .unstack("season").reindex(columns=SEASONS).fillna("–"))
    grid.columns = [SEASON_NAMES[c] for c in grid.columns]
    st.dataframe(grid.rename_axis("Year").reset_index(), hide_index=True, width='stretch')

# ---------------------------------------------------------------- relays
if view == "Relay titles":
    rel = titles[titles["title_type"] == "Relay"].sort_values(["year_won", "season", "event"])
    if rel.empty:
        st.info("No relay titles match these filters.")
    else:
        st.subheader(plural(len(rel), "relay title"))
        st.dataframe(rel[["year_won", "season", "gender", "event", "who", "mark", "note"]].rename(columns={
            "year_won": "Year", "season": "Season", "gender": "Gender", "event": "Event", "who": "Runners",
            "mark": "Mark", "note": "Note"}), hide_index=True, width='stretch')

# ---------------------------------------------------------------- data & export
if view == "Data & export":
    st.write("Everything below follows the filters at the top of the page.")
    export = titles.sort_values(["year_won", "season", "title_type", "event"])[
        ["title_type", "year_won", "season", "gender", "event", "category", "who", "mark", "note"]].rename(columns={
        "title_type": "Title Type", "year_won": "Year Won", "season": "Season", "gender": "Gender", "event": "Event",
        "category": "Event Category", "who": "Athlete or Relay Team", "mark": "Mark", "note": "Note"})
    st.dataframe(export, hide_index=True, width='stretch')
    d1, d2 = st.columns(2)
    d1.download_button("Download these titles (CSV)", export.to_csv(index=False).encode("utf-8"),
                       file_name="tatnall_state_titles_filtered.csv", mime="text/csv")
    tot_export = totals[["athlete", "gender", "grad_year", *SEASONS, "relay", "total"]].rename(columns={
        "athlete": "Athlete", "gender": "Gender", "grad_year": "Graduation Year", "relay": "Relay Titles", "total": "Total Titles"})
    d2.download_button("Download athlete totals (CSV)", tot_export.to_csv(index=False).encode("utf-8"),
                       file_name="tatnall_athlete_totals_filtered.csv", mime="text/csv")

# ---------------------------------------------------------------- SQL
PRESETS = {
    "Most titles, individual + relay": "SELECT athlete, gender, grad_year, individual_titles, relay_titles, total_titles\n"
                                       "FROM v_athlete_totals\nORDER BY total_titles DESC, grad_year\nLIMIT 15;",
    "Every relay title with its runners": "SELECT year_won, season, gender, event, runners, mark, note\n"
                                          "FROM v_relay_titles\nORDER BY year_won, season, event;",
    "Girls vs boys, individual and relay": "SELECT gender, title_type, COUNT(*) AS titles\nFROM v_all_titles\n"
                                           "GROUP BY gender, title_type;",
    "Titles by graduating class": "SELECT grad_year AS class, SUM(total_titles) AS titles, COUNT(*) AS athletes\n"
                                  "FROM v_athlete_totals\nWHERE grad_year IS NOT NULL AND total_titles > 0\n"
                                  "GROUP BY grad_year\nORDER BY titles DESC;",
    "Show the schema": "SELECT type, name, sql FROM sqlite_master\nWHERE type IN ('table','view','trigger')\nORDER BY type, name;",
}
if view == "SQL":
    st.write("Runs against the database read-only, so nothing here can change it. The filters at the top do not apply.")
    preset = st.selectbox("Start from", list(PRESETS))
    sql = st.text_area("SQL", PRESETS[preset], height=160)
    if st.button("Run query", type="primary"):
        try:
            with connect() as con:
                result = pd.read_sql_query(sql, con)
            st.caption(f"{len(result)} rows")
            st.dataframe(result, hide_index=True, width='stretch')
            st.download_button("Download result (CSV)", result.to_csv(index=False).encode("utf-8"),
                               file_name="query_result.csv", mime="text/csv")
        except Exception as err:  # show SQL errors to the user instead of crashing the app
            st.error(f"Query failed: {err}")

st.caption("Source: Tatnall state championship record (individual and relay titles); graduation years from DIAA and "
           "MileSplit results. Relay runners listed by surname only are shown that way.")
