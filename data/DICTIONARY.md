# Data dictionary

Original source format: https://cricsheet.org/format/json/ . Source ZIP is unchanged.

## matches.csv
| Field | Meaning |
|---|---|
| match_id | Original JSON file stem; read as string |
| date, year | First recorded date and its calendar year |
| original_season | Original Cricsheet season label (read as string) |
| team1_original, team2_original | Original team strings |
| team1, team2 | Explicitly consolidated franchise name strings |
| venue, city | Recorded site and town (city may be blank) |
| toss_winner, toss_decision | Recorded toss winner (normalized) and bat/field choice |
| winner_original, winner | Recorded winner or eliminator winner, original and normalized; blank if absent |
| result | decided, eliminator, or source result string |
| method | Outcome method if recorded; otherwise blank |
| stage | Event stage, if supplied |
| scheduled_overs | Match-over allotment recorded in source |
| player_of_match | Pipe-separated names if present |
| innings_recorded | Number of innings objects |

## innings.csv
| Field | Meaning |
|---|---|
| match_id, year, innings | Match identifier, date year, 1-based innings index |
| super_over | True for tiebreak innings |
| batting_team | Normalized batting franchise |
| total_runs | Sum of delivery runs plus pre/post innings penalties |
| legal_balls | Sum of legal deliveries |
| team_wickets | Wicket events excluding non-wicket exits |
| pre_post_penalty_runs | Penalties outside deliveries |
| target_runs, target_overs | Recorded target info, often blank |

## deliveries.csv
| Field | Meaning |
|---|---|
| match_id, year, innings | Source match, calendar year, innings index |
| super_over | Tiebreak flag |
| over_zero_based | Original zero-based over number |
| delivery_sequence | Sequential recorded deliveries within over (includes illegal balls); part of unique key |
| actual_delivery | Source delivery designation — read as a string, not decimal |
| phase | Fixed analytical six/ nine/ five-over phase, or Super Over |
| batting_team, bowling_team | Consolidated franchise names |
| batter, bowler | Original recorded player names |
| batter_id, bowler_id | Cricsheet registry person identifiers |
| batter_runs, extra_runs, total_runs | Batter, extras and total runs on delivery |
| wide_runs, no_ball_runs, bye_runs, leg_bye_runs, penalty_runs | Extra types, zero when absent |
| legal_ball | 1 if not a wide/no-ball; 0 otherwise |
| bowler_runs | Batter + wides + no-balls |
| bowler_wickets | Dismissals credited to bowler |
| team_wickets | Dismissal events excluding non-wicket retirements |
| four, six | True scoring boundary indicator, excludes flagged non-boundaries |
| dismissal_kinds | Pipe-separated dismissal codes, blank if none |

## Report tables
- `team_summary.csv`: appearances, decided matches, wins, losses, without-winner count, percentage of decided games.
- `season_summary.csv`: year, match count, decided count, regular runs, legal balls, recorded deliveries, six-ball scoring rate.
- `batting_leaders.csv`: player ID, runs, legal deliveries, matches batted in, boundaries, observed display name, explicitly defined runs per 100 legal deliveries.
- `bowling_leaders.csv`: player ID, wickets, conceded runs, legal balls, matches bowled in, observed display name, economy.
- `toss_summary.csv`: decision, decided matches, winner count and percentage where toss winner won.
- `venue_summary.csv`: exact recorded venue name, eligible first innings, total runs, legal balls, scoring rate.
- `phase_summary.csv`: fixed phase, runs, legal balls, wicket events, deliveries, scoring and wicket rate.
- `batting_order_summary.csv`: eligible conventional wins by batting order and percentage.
- Empty rates mean unavailable (e.g., zero legal deliveries).

Data license: Cricsheet, ODC-By 1.0 (see original LICENSE.txt).
