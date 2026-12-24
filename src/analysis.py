"""Original Cricsheet JSON -> tidy CSVs, auditable cricket metrics and charts."""
from pathlib import Path
from zipfile import ZipFile
import json
import hashlib
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
TEAM_ALIASES = {
    "Royal Challengers Bangalore": "Royal Challengers Bengaluru",
    "Delhi Daredevils": "Delhi Capitals",
    "Kings XI Punjab": "Punjab Kings",
    "Rising Pune Supergiants": "Rising Pune Supergiant",
}
BOWLER_WICKETS = {"caught", "caught and bowled", "bowled", "lbw", "stumped", "hit wicket"}
NON_WICKET_EXITS = {"retired hurt", "retired not out", "absent hurt"}
PHASES = ["Powerplay (1–6)", "Middle (7–15)", "Death (16–20)"]

def canonical(team):
    return TEAM_ALIASES.get(team, team)

def outcome_info(info):
    result = info["outcome"]
    if result.get("winner"):
        return result["winner"], "decided"
    if result.get("eliminator"):
        return result["eliminator"], "eliminator"
    return "", str(result.get("result", "unknown"))

def delivery_metrics(d):
    runs, extras = d["runs"], d.get("extras", {})
    if runs["batter"] + runs["extras"] != runs["total"]:
        raise ValueError("Delivery run total does not reconcile")
    if sum(extras.values()) != runs["extras"]:
        raise ValueError("Extras do not reconcile")
    kinds = [w["kind"] for w in d.get("wickets", [])]
    legal = not (extras.get("wides",0) or extras.get("noballs",0))
    return {
        "batter_runs": runs["batter"], "extra_runs": runs["extras"], "total_runs": runs["total"],
        "wide_runs": extras.get("wides",0), "no_ball_runs": extras.get("noballs",0),
        "bye_runs": extras.get("byes",0), "leg_bye_runs": extras.get("legbyes",0),
        "penalty_runs": extras.get("penalty",0), "legal_ball": int(legal),
        "bowler_runs": runs["batter"] + extras.get("wides",0) + extras.get("noballs",0),
        "bowler_wickets": sum(k in BOWLER_WICKETS for k in kinds),
        "team_wickets": sum(k not in NON_WICKET_EXITS for k in kinds),
        "four": int(runs["batter"] == 4 and not runs.get("non_boundary", False)),
        "six": int(runs["batter"] == 6 and not runs.get("non_boundary", False)),
        "dismissal_kinds": "|".join(kinds)
    }

def verify_archive(root):
    manifest = json.loads((root/"data/source_manifest.json").read_text())
    archive = root/"data/original/ipl_male_json.zip"
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    if actual != manifest["sha256"]:
        raise ValueError("Archive does not match source manifest. Use download_data.py to restore.")
    return archive, manifest

def parse_archive(root=ROOT):
    root = Path(root)
    path, manifest = verify_archive(root)
    match_rows, ball_rows, inning_rows = [], [], []
    with ZipFile(path) as z:
        names = sorted(n for n in z.namelist() if n.endswith(".json"))
        if len(names) != manifest["original_json_matches"]:
            raise ValueError("Match file count differs from source manifest.")
        for name in names:
            x = json.loads(z.read(name))
            info = x["info"]
            match_id = Path(name).stem
            team1, team2 = info["teams"]
            winner, result = outcome_info(info)
            toss = info.get("toss", {})
            registry = info["registry"]["people"]
            date = info["dates"][0]
            if info.get("event", {}).get("name") != "Indian Premier League":
                raise ValueError(f"Unexpected competition in {match_id}")
            if winner and winner not in [team1,team2]:
                raise ValueError(f"Invalid winner in {match_id}")
            match_rows.append({
                "match_id": match_id, "date": date, "year": int(date[:4]),
                "original_season": str(info["season"]),
                "team1_original": team1, "team2_original": team2,
                "team1": canonical(team1), "team2": canonical(team2),
                "venue": info["venue"], "city": info.get("city",""),
                "toss_winner": canonical(toss.get("winner","")), "toss_decision": toss.get("decision",""),
                "winner_original": winner, "winner": canonical(winner),
                "result": result, "method": info["outcome"].get("method",""),
                "stage": info["event"].get("stage",""), "scheduled_overs": info["overs"],
                "player_of_match": "|".join(info.get("player_of_match",[])),
                "innings_recorded": len(x.get("innings",[]))
            })
            for j, inn in enumerate(x.get("innings",[]), 1):
                batting = inn["team"]
                bowling = team2 if batting == team1 else team1
                super_over = bool(inn.get("super_over",False))
                pre_post = sum(inn.get("penalty_runs",{}).values())
                inning_runs = pre_post; inning_balls = 0; inning_wickets = 0
                for over in inn.get("overs",[]):
                    num = over["over"]
                    phase = "Super Over" if super_over else PHASES[0 if num < 6 else 1 if num < 15 else 2]
                    for seq, d in enumerate(over["deliveries"],1):
                        v=delivery_metrics(d)
                        inning_runs += v["total_runs"]; inning_balls += v["legal_ball"]
                        inning_wickets += v["team_wickets"]
                        ball_rows.append({
                            "match_id": match_id, "year": int(date[:4]), "innings": j,
                            "super_over": super_over, "over_zero_based": num, "delivery_sequence": seq,
                            "actual_delivery": d.get("actual_delivery",""), "phase": phase,
                            "batting_team": canonical(batting), "bowling_team": canonical(bowling),
                            "batter": d["batter"], "batter_id": registry[d["batter"]],
                            "bowler": d["bowler"], "bowler_id": registry[d["bowler"]],
                            **v
                        })
                inning_rows.append({
                    "match_id": match_id, "year": int(date[:4]), "innings": j,
                    "super_over": super_over, "batting_team": canonical(batting),
                    "total_runs": inning_runs,"legal_balls": inning_balls,
                    "team_wickets": inning_wickets,"pre_post_penalty_runs": pre_post,
                    "target_runs": inn.get("target",{}).get("runs"),
                    "target_overs": inn.get("target",{}).get("overs")
                })
    matches = pd.DataFrame(match_rows).sort_values(["date","match_id"]).reset_index(drop=True)
    balls = pd.DataFrame(ball_rows)
    innings = pd.DataFrame(inning_rows)
    if matches.match_id.duplicated().any() or balls.duplicated(["match_id","innings","over_zero_based","delivery_sequence"]).any():
        raise ValueError("Unexpected duplicate identifiers")
    if not balls.match_id.isin(matches.match_id).all():
        raise ValueError("Delivery match identifier not found")
    return matches, balls, innings

def pct(k, n):
    return 100*k/n if n else float("nan")

def display_name(df, id_col, name_col):
    # A player can appear under multiple names; choose the most frequent observed spelling.
    counts = df.groupby([id_col,name_col]).size().reset_index(name="n")
    return counts.sort_values([id_col,"n",name_col],ascending=[True,False,True]).drop_duplicates(id_col).set_index(id_col)[name_col]

def tables(matches, balls, innings):
    m = matches.copy()
    regular = balls[~balls.super_over].copy()
    reginn = innings[~innings.super_over].copy()
    decided = m[m.winner.ne("")].copy()
    decided["toss_winner_won"] = decided.toss_winner.eq(decided.winner)
    participants = pd.concat([m[["match_id","team1","winner"]].rename(columns={"team1":"team"}),
                              m[["match_id","team2","winner"]].rename(columns={"team2":"team"})],ignore_index=True)
    participants["win"] = participants.team.eq(participants.winner)
    participants["decided"] = participants.winner.ne("")
    team = participants.groupby("team",as_index=False).agg(matches=("match_id","size"),
                                                         decided=("decided","sum"),wins=("win","sum"))
    team["losses"] = team.decided-team.wins
    team["without_winner"] = team.matches-team.decided
    team["win_pct_decided"] = 100*team.wins/team.decided
    team = team.sort_values(["wins","team"],ascending=[False,True])
    season=m.groupby("year",as_index=False).agg(matches=("match_id","size"))
    season["decided_matches"] = season.year.map(decided.groupby("year").size()).fillna(0).astype(int)
    bseason=regular.groupby("year",as_index=False).agg(runs=("total_runs","sum"),legal_balls=("legal_ball","sum"),
                               deliveries=("match_id","size"))
    bseason["runs_per_six_legal_balls"]=6*bseason.runs/bseason.legal_balls
    season=season.merge(bseason,on="year")
    # Batter strike rate uses only legal deliveries, expressly a defined rate not official scorecard SR.
    bat=regular.groupby("batter_id",as_index=False).agg(runs=("batter_runs","sum"),
       legal_deliveries=("legal_ball","sum"), matches=("match_id","nunique"), fours=("four","sum"),sixes=("six","sum"))
    bat["player"]=bat.batter_id.map(display_name(regular,"batter_id","batter"))
    bat["runs_per_100_legal_deliveries"]=100*bat.runs/bat.legal_deliveries.where(bat.legal_deliveries.ne(0))
    bat=bat.sort_values(["runs","batter_id"],ascending=[False,True])
    bowl=regular.groupby("bowler_id",as_index=False).agg(wickets=("bowler_wickets","sum"),
        runs_conceded=("bowler_runs","sum"),legal_balls=("legal_ball","sum"),matches=("match_id","nunique"))
    bowl["player"]=bowl.bowler_id.map(display_name(regular,"bowler_id","bowler"))
    bowl["economy"]=6*bowl.runs_conceded/bowl.legal_balls.where(bowl.legal_balls.ne(0))
    bowl=bowl.sort_values(["wickets","bowler_id"],ascending=[False,True])
    toss=decided[decided.toss_decision.isin(["bat","field"]) & decided.toss_winner.ne("")]
    toss=toss.groupby("toss_decision",as_index=False).agg(decided_matches=("match_id","size"),toss_winner_wins=("toss_winner_won","sum"))
    toss["toss_winner_win_pct"]=100*toss.toss_winner_wins/toss.decided_matches
    phase=regular.groupby("phase",as_index=False).agg(total_runs=("total_runs","sum"),legal_balls=("legal_ball","sum"),
         wickets=("team_wickets","sum"),deliveries=("match_id","size"))
    phase["runs_per_six_legal_balls"]=6*phase.total_runs/phase.legal_balls
    phase["wickets_per_100_legal_balls"]=100*phase.wickets/phase.legal_balls
    phase=phase.set_index("phase").reindex(PHASES).reset_index()
    # Compare scoring at venues only for first regular innings recorded, including shortened games.
    first=reginn[reginn.innings.eq(1)].merge(m[["match_id","venue"]],on="match_id",validate="one_to_one")
    venue=first.groupby("venue",as_index=False).agg(recorded_first_innings=("match_id","size"),
        runs=("total_runs","sum"),legal_balls=("legal_balls","sum"))
    venue["runs_per_six_legal_balls"]=6*venue.runs/venue.legal_balls
    venue=venue[venue.recorded_first_innings.ge(20) & venue.legal_balls.gt(0)].sort_values("runs_per_six_legal_balls",ascending=False)
    venue = venue.reset_index(drop=True)
    # Outcomes by batting order; include only decided matches with two regular innings and known order;
    # DLS and eliminator excluded to isolate conventional wins.
    order=reginn.pivot(index="match_id",columns="innings",values="batting_team").rename(columns={1:"bat_first",2:"bat_second"})
    order=m[["match_id","winner","result","method"]].merge(order,on="match_id")
    order=order[order.result.eq("decided") & order.method.eq("") & order.bat_first.notna() & order.bat_second.notna()]
    first_wins=int(order.winner.eq(order.bat_first).sum())
    second_wins=int(order.winner.eq(order.bat_second).sum())
    batting_order=pd.DataFrame([{"winner_batting_order":"First","wins":first_wins},
                                {"winner_batting_order":"Second","wins":second_wins}])
    batting_order["win_pct"]=100*batting_order.wins/len(order)
    audit={"matches":int(len(m)), "delivery_records":int(len(balls)),
        "regular_delivery_records":int(len(regular)), "super_over_delivery_records":int(balls.super_over.sum()),
        "innings":int(len(innings)), "super_over_innings":int(innings.super_over.sum()),
        "legal_balls_regular":int(regular.legal_ball.sum()),"decided_matches":int(len(decided)),
        "matches_without_winner":int(len(m)-len(decided)), "eliminator_decisions":int(m.result.eq("eliminator").sum()),
        "matches_with_special_outcome_method":int(m.method.ne("").sum()),"first_date":str(m.date.min()),"last_date":str(m.date.max()),
         "seasons":int(m.year.nunique()),"franchises_normalized":int(len(team)),
         "toss_winner_wins":int(decided.toss_winner_won.sum()),
         "toss_winner_decided_pct":pct(decided.toss_winner_won.sum(),len(decided)),
         "conventional_batting_order_matches":int(len(order)),
         "regular_runs":int(regular.total_runs.sum())}
    return {"season_summary":season,"team_summary":team,"batting_leaders":bat,
        "bowling_leaders":bowl,"toss_summary":toss,"phase_summary":phase,
        "venue_summary":venue,"batting_order_summary":batting_order},audit

def charts(t, figures):
    plt.rcParams.update({"font.size":10,"figure.facecolor":"white","axes.spines.top":False,
                         "axes.spines.right":False,"axes.titleweight":"bold"})
    blue="#286589"; orange="#C26B39"; green="#238675"
    def finish(fig, name):
        fig.tight_layout(rect=(0,.04,1,1))
        fig.text(.01,.01,"Source: Cricsheet IPL JSON snapshot · regular innings unless noted",fontsize=8,color="#555")
        fig.savefig(figures/name,dpi=160); plt.close(fig)
    s=t["season_summary"]
    fig,ax=plt.subplots(figsize=(10,4.8)); ax.bar(s.year,s.matches,color=blue)
    ax.set(title="IPL matches represented in the source, by year",ylabel="Recorded matches",xlabel="Calendar year")
    ax.set_xticks(s.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.15)
    finish(fig,"01_season_matches.png")
    fig,ax=plt.subplots(figsize=(10,4.8)); ax.plot(s.year,s.runs_per_six_legal_balls,color=blue,marker="o",lw=2.5)
    ax.set(title="Scoring rate by IPL season",ylabel="Team runs per six legal deliveries",xlabel="Calendar year")
    ax.set_xticks(s.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.2)
    finish(fig,"02_scoring_trend.png")
    for key,x_col,label,title,color,name in [
        ("team_summary","wins","Recorded match wins","Most recorded wins by franchise",blue,"03_team_wins.png"),
        ("batting_leaders","runs","Batter runs","Leading run scorers",orange,"04_batting_leaders.png"),
        ("bowling_leaders","wickets","Bowler-credited wickets","Leading wicket takers",green,"05_bowling_leaders.png")]:
        d=t[key].head(10).iloc[::-1]
        fig,ax=plt.subplots(figsize=(9.2,5.5)); bars=ax.barh(d["team" if key=="team_summary" else "player"],d[x_col],color=color)
        ax.bar_label(bars,padding=4); ax.set_xlim(0,d[x_col].max()*1.16); ax.set(title=title,xlabel=label); ax.grid(axis="x",alpha=.15)
        finish(fig,name)
    d=t["toss_summary"]
    fig,ax=plt.subplots(figsize=(7.8,4.8)); bars=ax.bar(d.toss_decision,d.toss_winner_win_pct,color=[blue,green])
    ax.bar_label(bars,labels=[f"{r.toss_winner_win_pct:.1f}%  (n={r.decided_matches})" for r in d.itertuples()],padding=5)
    ax.axhline(50,color="#777",ls="--",label="50% reference"); ax.set(ylim=(0,100),title="Toss winner's match win rate by decision",ylabel="Win percentage among decided matches",xlabel="Toss decision"); ax.legend(frameon=False)
    finish(fig,"06_toss_outcomes.png")
    d=t["phase_summary"]
    fig,ax=plt.subplots(figsize=(8.8,4.8)); bars=ax.bar(d.phase,d.runs_per_six_legal_balls,color=[blue,green,orange])
    ax.bar_label(bars,fmt="%.2f",padding=5); ax.set(ylim=(0,d.runs_per_six_legal_balls.max()*1.2),title="Scoring rate across innings phases",ylabel="Team runs per six legal deliveries")
    finish(fig,"07_phase_scoring.png")
    d=t["venue_summary"].head(10).iloc[::-1]
    fig,ax=plt.subplots(figsize=(11,6)); labels=[v if len(v)<45 else v[:42]+"…" for v in d.venue]
    bars=ax.barh(labels,d.runs_per_six_legal_balls,color=orange)
    ax.bar_label(bars,labels=[f"{r.runs_per_six_legal_balls:.2f} (n={r.recorded_first_innings})" for r in d.itertuples()],padding=4,fontsize=9)
    ax.set_xlim(0,d.runs_per_six_legal_balls.max()*1.38); ax.set(title="First-innings scoring rates at venues with 20+ innings",xlabel="Team runs per six legal deliveries")
    finish(fig,"08_venue_scoring.png")

def run(root=ROOT):
    root=Path(root)
    output=root/"data/processed"; reports=root/"reports"; figures=reports/"figures"
    for p in (output,reports,figures): p.mkdir(parents=True,exist_ok=True)
    matches,balls,innings=parse_archive(root)
    for name,df in [("matches",matches),("deliveries",balls),("innings",innings)]:
        df.to_csv(output/f"{name}.csv",index=False)
    tab,audit=tables(matches,balls,innings)
    for name,df in tab.items(): df.to_csv(reports/f"{name}.csv",index=False,float_format="%.4f")
    (reports/"metrics.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
    quality={"unique_matches":int(matches.match_id.nunique()),"unique_delivery_keys":int(len(balls.drop_duplicates(["match_id","innings","over_zero_based","delivery_sequence"]))),
             "total_delivery_rows":int(len(balls)),"matches_with_blank_city":int(matches.city.eq("").sum()),
             "matches_missing_player_of_match":int(matches.player_of_match.eq("").sum()),
             "penalty_runs_outside_deliveries":int(innings.pre_post_penalty_runs.sum()),
             "delivery_run_reconciliations_failed":int((balls.batter_runs+balls.extra_runs != balls.total_runs).sum())}
    (reports/"data_quality.json").write_text(json.dumps(quality,indent=2),encoding="utf-8")
    charts(tab,figures)
    return tab,audit
