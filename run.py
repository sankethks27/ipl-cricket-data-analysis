from src.analysis import run

if __name__ == "__main__":
    t,m = run()
    print(f"Matches: {m['matches']:,}")
    print(f"Deliveries: {m['delivery_records']:,}")
    print(f"Coverage: {m['first_date']} to {m['last_date']}")
    print(f"Matches with winner: {m['decided_matches']:,}")
    print(f"Toss winner won: {m['toss_winner_decided_pct']:.2f}% of decided matches")
    for key,cols in [("team_summary",["team","matches","wins"]),
                     ("batting_leaders",["player","runs"]),
                     ("bowling_leaders",["player","wickets"])]:
        print("\n"+key.replace("_"," ").title())
        print(t[key][cols].head(5).to_string(index=False))
    print("\nSaved three processed CSVs, eight summary tables, metrics and eight charts.")
