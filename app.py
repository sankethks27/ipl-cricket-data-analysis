from pathlib import Path
import json
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
FIGURES = REPORTS / "figures"

st.set_page_config(page_title="IPL Cricket Data Analysis", page_icon="🏏", layout="wide")

@st.cache_data
def load_csv(name):
    return pd.read_csv(REPORTS / name)

@st.cache_data
def load_metrics():
    with open(REPORTS / "metrics.json", encoding="utf-8") as f:
        return json.load(f)

metrics = load_metrics()
seasons = load_csv("season_summary.csv")
teams = load_csv("team_summary.csv")
phases = load_csv("phase_summary.csv")
batting = load_csv("batting_leaders.csv")
bowling = load_csv("bowling_leaders.csv")
toss = load_csv("toss_summary.csv")
venues = load_csv("venue_summary.csv")

st.title("🏏 IPL Cricket Data Analysis")
st.caption("Project 02 · Python · Pandas · Exploratory Data Analysis · Visualization")
st.info(
    "Historical descriptive analysis of the Cricsheet male IPL archive. "
    "This dashboard is not a prediction engine, betting tool, or claim about future results. "
    "Data coverage is limited to the archived matches; see the repository README for methodology and attribution."
)

a,b,c,d = st.columns(4)
a.metric("Recorded matches", f"{metrics['matches']:,}")
b.metric("Delivery records", f"{metrics['delivery_records']:,}")
c.metric("Seasons", f"{metrics['seasons']:,}")
d.metric("Regular-play runs", f"{metrics['regular_runs']:,}")

tab1,tab2,tab3,tab4,tab5 = st.tabs(
    ["Season trends","Teams","Player leaders","Match phases & toss","Venues & methodology"]
)

with tab1:
    st.subheader("Scoring rate by season")
    selected_years = st.multiselect(
        "Filter seasons", sorted(seasons["year"].astype(int).tolist()),
        default=sorted(seasons["year"].astype(int).tolist())
    )
    view = seasons[seasons["year"].isin(selected_years)].sort_values("year")
    st.line_chart(view.set_index("year")["runs_per_six_legal_balls"])
    st.bar_chart(view.set_index("year")["matches"])
    st.dataframe(view, use_container_width=True, hide_index=True)
    img = FIGURES / "02_scoring_trend.png"
    if img.exists():
        st.image(str(img), caption="Scoring trend from the reproducible analysis", use_container_width=True)

with tab2:
    st.subheader("Franchise results")
    metric = st.radio("Rank teams by", ["wins","win_pct_decided","matches"], horizontal=True,
        format_func=lambda x: {"wins":"Total wins","win_pct_decided":"Win percentage (decided matches)","matches":"Appearances"}[x])
    ranked = teams.sort_values(metric, ascending=False)
    st.bar_chart(ranked.set_index("team")[metric])
    st.dataframe(ranked, use_container_width=True, hide_index=True)
    st.caption("Win percentages exclude matches without a recorded winner. Historical franchise names are consolidated as documented in the repository.")

with tab3:
    st.subheader("Batting leaders")
    top_n = st.slider("Number of players", 5, 30, 15)
    st.dataframe(batting.head(top_n)[["player","runs","matches","fours","sixes","runs_per_100_legal_deliveries"]], use_container_width=True, hide_index=True)
    st.subheader("Bowling leaders")
    st.dataframe(bowling.head(top_n)[["player","wickets","runs_conceded","matches","economy"]], use_container_width=True, hide_index=True)
    st.caption("Player rankings reflect this archived dataset snapshot and the project’s documented definitions.")

with tab4:
    st.subheader("Scoring and wickets by innings phase")
    st.bar_chart(phases.set_index("phase")[["runs_per_six_legal_balls","wickets_per_100_legal_balls"]])
    st.dataframe(phases, use_container_width=True, hide_index=True)
    st.subheader("Toss outcomes")
    st.dataframe(toss, use_container_width=True, hide_index=True)
    st.metric("Toss winner also won (decided matches)", f"{metrics['toss_winner_decided_pct']:.1f}%")
    st.caption("This is an observed association, not evidence that winning the toss causes a match win.")

with tab5:
    st.subheader("Venue scoring")
    st.dataframe(venues, use_container_width=True, hide_index=True)
    st.subheader("Data coverage")
    st.json({
        "First match date": metrics["first_date"],
        "Last match date": metrics["last_date"],
        "Matches without recorded winner": metrics["matches_without_winner"],
        "Regular legal balls": metrics["legal_balls_regular"],
        "Super-over delivery records": metrics["super_over_delivery_records"],
    })
    st.markdown(
        """
        **Source and attribution:** [Cricsheet](https://cricsheet.org/downloads/).
        Original data is distributed under the Open Data Commons Attribution License v1.0.
        This project is not affiliated with the IPL or Cricsheet.

        **Important limitations:** The archive is a snapshot and may omit matches without recorded play.
        Toss comparisons are descriptive, venue labels are not fully normalized, and season or player
        totals depend on match coverage and opportunities. No future-performance or betting advice is provided.
        See [README and methodology](https://github.com/sankethks27/ipl-cricket-data-analysis).
        """
    )

st.divider()
st.caption("Built for an educational Data Science portfolio. Source tables and methodology are available in the GitHub repository.")
