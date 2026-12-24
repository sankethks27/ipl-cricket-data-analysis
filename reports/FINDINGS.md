# IPL Cricket Data Analysis — Findings

## Executive summary
This report uses the pinned original Cricsheet IPL archive and defines its own descriptive metrics. It is not an official league record book or future-performance forecast.

| KPI | Value |
|---|---:|
| Matches represented | 1,243 |
| Date range | 18 April 2008 – 31 May 2026 |
| Calendar seasons | 19 |
| Normalized franchises | 15 |
| Recorded deliveries (including Super Overs) | 295,732 |
| Regular innings deliveries | 295,557 |
| Regular legal balls | 284,465 |
| Regular team runs | 401,423 |
| Match winners recorded | 1,234 |
| Matches without a winner | 9 |
| Eliminator-decided matches | 16 |
| Super Over innings | 34 |
| Decided matches won by toss winner | 634 (51.38%) |

## 1. Season coverage and scoring changes

The archive includes 58 matches dated in 2008 through 74 matches dated in 2026, with varying match counts by year. The recorded team scoring rate per six legal balls rises from 8.31 in 2008 to 9.88 in 2026. The observed rate in 2023 is 8.99 and in 2025 it is 9.63.

The sample is the source's available matches, not a guarantee of every scheduled IPL match. Differences can reflect playing conditions, rules, batting skill and schedule composition. We have not isolated any single causal explanation.

[Match coverage](figures/01_season_matches.png) and [scoring trend](figures/02_scoring_trend.png).

## 2. Franchise performance
Franchises with the five highest **recorded match-win counts** (including the tie) after alias consolidation:

| Franchise | Represented matches | Wins |
|---|---:|---:|
| Mumbai Indians | 291 | 157 |
| Chennai Super Kings | 266 | 148 |
| Royal Challengers Bengaluru | 286 | 145 |
| Kolkata Knight Riders | 278 | 142 |
| Delhi Capitals | 281 | 129 |
| Punjab Kings (tied) | 278 | 129 |

Matches with no winner count in appearances but not in win-rate denominators. More historical matches create more opportunities to win; use team_summary.csv to investigate win percentages with a minimum-games threshold. No roster-adjusted or opponent-adjusted comparison is attempted.

[Team wins](figures/03_team_wins.png).

## 3. Batting and bowling leaderboards (regular innings)

| Batter (source display name) | Runs | Bowler (source display name) | Credited wickets |
|---|---:|---|---:|
| V Kohli | 9,336 | YS Chahal | 233 |
| RG Sharma | 7,329 | B Kumar | 226 |
| S Dhawan | 6,769 | SP Narine | 207 |
| DA Warner | 6,565 | PP Chawla | 192 |
| KL Rahul | 5,815 | JJ Bumrah | 187 |

R Ashwin also has 187 wickets, tied at the fifth-highest wicket count.

Aggregate runs and bowling-credit dismissals use the original ball data, excluding Super Overs. Players use registry IDs. Career totals depend on opportunities and years played; they are not a complete ability ranking. The project-defined batting runs per 100 legal deliveries is not claimed as official strike rate.

[Batting leaderboard](figures/04_batting_leaders.png) and [bowling leaderboard](figures/05_bowling_leaders.png).

## 4. Toss and batting order

Among 1,234 matches with a recorded winner, the toss winner wins 634 (51.38%). When the toss winner chose to bat, 188/414 (45.41%) also won; when choosing to field, 446/820 (54.39%) also won.

Separately, among 1,195 conventional decided matches with two known regular innings and no recorded special method or eliminator, the team batting second wins 650 (54.39%) vs 545 (45.61%) batting first. This is not evidence that fielding first causes a win: decisions respond to venue, weather, teams, conditions and other context.

[Toss chart](figures/06_toss_outcomes.png).

## 5. Innings phases

| Fixed over band | Legal balls | Runs per six legal balls | Team wickets per 100 legal balls |
|---|---:|---:|---:|
| Powerplay (1–6) | 89,153 | 8.09 | 4.01 |
| Middle (7–15) | 131,526 | 7.95 | 4.34 |
| Death (16–20) | 63,786 | 10.06 | 8.43 |

The later band has both a greater recorded scoring rate and higher wicket event rate. This illustrates a scoring/risk trade-off in the observations, but the late-innings sample excludes innings that ended earlier, and over-band definitions may not match actual field restrictions in shortened fixtures.

[Phase scoring chart](figures/07_phase_scoring.png).

## 6. Venues

For exact source venue strings with at least 20 recorded first innings, Arun Jaitley Stadium has an observed rate of 9.74 runs per six legal balls (n=30); M Chinnaswamy Stadium, Bengaluru has 9.32 (n=62). The data do not establish inherent pitch effects; historical venue naming, opponents, season, weather and available sample matter. Venue aliases are not merged.

[Venue chart](figures/08_venue_scoring.png).

## 7. Data quality and provenance

- 1,243 unique match IDs; 295,732 unique delivery keys.
- Zero delivery arithmetic reconciliation failures.
- 51 matches with blank city and 9 with no player of match recorded (retained as missing).
- 175 Super Over delivery records retained but excluded from regular scoring and player aggregates.
- Source archive verified by SHA-256; no synthetic records used.

## Practical next steps

A media analyst can use the tables as a consistent historical reporting base, evaluate year-specific leaders, and communicate denominators. A team analyst should control for opportunity, opponent and match conditions before drawing tactical conclusions, and validate against official scorecards if exact official statistics are needed.

**Data attribution:** Cricsheet, https://cricsheet.org/downloads/. Original and adapted database under ODC Attribution License v1.0; original notice is provided in data/original/LICENSE.txt. Snapshot as retrieved on 21 December 2026.
