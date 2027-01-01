# Project 02 — IPL Cricket Data Analysis

## Steamlit Live Application

https://sanketh-ipl-analysis.streamlit.app/

**Phase 21 · Beginner · Python, Pandas, EDA, data visualization**

## Real-world problem
A cricket media or team analytics team needs a reliable historical match and delivery dataset to summarize IPL trends, compare franchises and players, and understand match scoring patterns. The deliverable is a reproducible descriptive briefing, not a prediction engine, gambling system, or claim about a team's future performance.

## Original data
The entire downloaded Cricsheet male IPL JSON archive is included, with 1,243 original match JSON files plus its README and license. It is not synthetic and you do not need a Kaggle account. Cricsheet publishes data in an open format; its archive may be updated as matches are added or corrected, so this project pins and verifies the actual downloaded version.

- Source: https://cricsheet.org/downloads/
- Archive: https://cricsheet.org/downloads/ipl_male_json.zip
- Documentation: https://cricsheet.org/format/json/
- Attribution and SHA-256: `data/source_manifest.json`
- Data license: Open Data Commons Attribution License v1.0 (ODC-By). See the unmodified `data/original/LICENSE.txt` and https://cricsheet.org/licensing/.

**Attribution:** Original match data from Cricsheet (https://cricsheet.org/). Derived CSV datasets and all statistical visualizations are adaptations of that data. The upstream archive and notices have been preserved. This project is not affiliated with the league or Cricsheet.

## Research questions
1. How many recorded matches and deliveries are available for each season?
2. How has observed scoring rate changed over the years?
3. Which franchises have the most recorded wins? How does that differ from the win percentage?
4. Who are the top run scorers and wicket takers in this snapshot?
5. How often does the toss winner also win the match, and how does that vary by decision?
6. How do team scoring and wicket rates vary across innings phases?
7. What are the observed first-innings scoring rates at venues with adequate data?

## Run locally (Windows PowerShell)
Extract the ZIP and open the folder containing `run.py` in VS Code. Python 3.10+ recommended.

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

To run the notebook (no PATH or PowerShell execution-policy change needed):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt
.\.venv\Scripts\python.exe -m jupyterlab
```

Open `notebooks/ipl_cricket_analysis.ipynb` and choose **Run → Run All Cells**. Use your project folder as Jupyter's starting directory. macOS/Linux users can substitute `.venv/bin/python` for the Windows interpreter path.

`python run.py` rebuilds all tables and figures directly from the included archive; the pre-generated CSVs and charts are already included for exploration. Run `python download_data.py` to verify the original archive and restore source notices. A new upstream version may not match the pinned checksum; in that case use the included snapshot.

## Files
- `data/original/`: unmodified source ZIP (all match JSONs), original README and license.
- `data/source_manifest.json`: archive URL and SHA-256.
- `data/processed/matches.csv`: one row per match.
- `data/processed/deliveries.csv`: one row per recorded delivery.
- `data/processed/innings.csv`: one row per innings.
- `data/DICTIONARY.md`: definitions and transformation rules.
- `src/analysis.py`: parser, validation, summary and chart generation.
- `run.py`: pipeline entry point.
- `download_data.py`: provenance verification.
- `notebooks/ipl_cricket_analysis.ipynb`: tutorial with independent tasks.
- `reports/`: tables, JSON metrics, chart images, run log, test log, findings.
- `tests/`: automated unit and integrated data tests.
- `LEARNING_PLAN.md`: five-session instructions.

## Analytical rules
- Season year is calendar year of each match's first date. Original season label is preserved.
- Team renaming aliases are consolidated explicitly: Delhi Daredevils → Delhi Capitals; Kings XI Punjab → Punjab Kings; Royal Challengers Bangalore → Royal Challengers Bengaluru; Rising Pune Supergiants → Rising Pune Supergiant. Other historical franchises remain distinct.
- Match win counts use recorded winner or eliminator winner. Matches without winner are included in appearance counts but excluded from win percentages; losses are determined matches minus wins.
- A delivery record is not necessarily a legal ball; wides and no-balls count as zero legal balls. Disallow duplicated match and delivery keys; validate run and extras reconciliation.
- Super Over deliveries remain in the processed data but are excluded from regular batting, bowling, phase, rate and venue analyses. Match winners via eliminator count as wins. We use the source data, not an independent official scorecard reconciliation.
- Batter runs sum the batter component. The provided rate is *runs per 100 legal deliveries* (not a claim of official strike rate). Boundaries use batter 4/6 and exclude flagged non-boundaries.
- Bowler-credited wickets cover caught, caught and bowled, bowled, lbw, stumped, and hit wicket; run outs and retired/obstructing-field exits do not count. Team wickets exclude retired hurt and other non-wicket exits. Bowler runs are batter runs plus wides and no-ball extras, excluding byes, leg-byes, and penalty extras.
- Players grouped by Cricsheet registry ID, rather than potentially ambiguous name text. Display label is the most frequent spelling observed.
- Run/economy rates are per six legal balls; do not use decimal over notation as division.
- Phase is based on recorded over number, fixed at 1–6 / 7–15 / 16–20; shortened fixtures may have different actual field restrictions.
- Venue comparison uses recorded first regular innings with 20+ represented at the **exact recorded venue name**. Names are not normalized, and same venue can appear separately under aliases. Rates mitigate variable overs but do not fully adjust for shortened games, batting strength, season or conditions.
- Batting-order wins exclude eliminators, matches with reported special method and matches missing a regular batting order. Toss analysis includes decided matches (including eliminator and special-method outcomes) with known toss information.
- Missing city or player-of-match values remain missing, not guessed or backfilled. Missing records are not proof of missing real-world events; only the archived matches are analyzed.

## Limitations
This snapshot is not asserted to be every officially scheduled IPL match: Cricsheet may exclude matches that lacked recorded play. It is descriptive, historical data. Team wins depend on number of played matches, and player counts depend on career length and opportunities. The toss group's win percentage is not causal evidence. Venue and phase rates reflect different conditions and sample composition. No betting recommendations or forecasts are made.
