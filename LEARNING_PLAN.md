# Five-session learning plan
| Day | Focus | Deliverable |
|---|---|---|
| 1 | JSON, match/innings/delivery grain, keys, archive provenance | Inspect two original match JSONs and summarize schema |
| 2 | Flatten nested records and validate joins / cricket metrics | Rebuild the three processed CSVs and explain legal-ball logic |
| 3 | Pandas groupby, count, sum, sort, ratios | Reproduce franchise, batting and bowling leaderboards |
| 4 | Charts, phase, toss, batting order, venue comparisons | Reproduce eight charts and write your own descriptive findings |
| 5 | Tests, limitations, reproducibility, portfolio presentation | Publish reproducible code and a concise report with attribution |

## Independent practice (do not just run the notebook)
1. Select the latest season and compare its top five run scorers with the all-season leaders.
2. Verify that total franchise wins equals the number of matches with recorded winners.
3. Choose a player and trace one innings back to its original JSON.
4. Compare the rankings by raw wins and win percentage; apply a minimum of 50 decided matches.
5. Recalculate phase scoring excluding matches marked with an outcome method.
6. Explore venue aliases and show how grouping them changes rates; never merge based solely on similar spelling.
7. Explain why toss-win percentages do not measure the causal value of batting first.
8. Present one chart in an interview, with its numerator, denominator, scope and limitations.

## Portfolio checklist
- [ ] I can explain the three dataset grains and keys.
- [ ] I can distinguish deliveries from legal balls.
- [ ] I can explain how Super Overs and no-winner matches are handled.
- [ ] I can reproduce a chart from the source data.
- [ ] I understand player and franchise normalization.
- [ ] I can explain why the observed data do not establish causal claims.
- [ ] I have kept Cricsheet attribution and original license.
