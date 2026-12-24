import unittest
from src.analysis import (ROOT, canonical, outcome_info, delivery_metrics,parse_archive,tables)

class IPLTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matches,cls.balls,cls.innings=parse_archive(ROOT)
        cls.t,cls.a=tables(cls.matches,cls.balls,cls.innings)
    def test_pinned_source_count(self):
        self.assertEqual(len(self.matches),1243)
        self.assertEqual(len(self.balls),295732)
        self.assertEqual(int(self.innings.super_over.sum()),34)
        self.assertEqual(self.matches.match_id.nunique(),1243)
    def test_franchise_aliases(self):
        self.assertEqual(canonical("Delhi Daredevils"),"Delhi Capitals")
        self.assertEqual(canonical("Royal Challengers Bangalore"),"Royal Challengers Bengaluru")
        self.assertEqual(canonical("Deccan Chargers"),"Deccan Chargers")
    def test_no_ball_and_wide(self):
        d={"runs":{"batter":4,"extras":1,"total":5},"extras":{"noballs":1}}
        v=delivery_metrics(d)
        self.assertEqual(v["legal_ball"],0)
        self.assertEqual(v["bowler_runs"],5)
        self.assertEqual(v["four"],1)
        d={"runs":{"batter":0,"extras":2,"total":2},"extras":{"wides":2}}
        v=delivery_metrics(d)
        self.assertEqual(v["legal_ball"],0); self.assertEqual(v["bowler_runs"],2)
    def test_bowling_wickets(self):
        d={"runs":{"batter":0,"extras":0,"total":0},"wickets":[{"kind":"run out"},{"kind":"retired hurt"}]}
        v=delivery_metrics(d)
        self.assertEqual(v["bowler_wickets"],0); self.assertEqual(v["team_wickets"],1)
        d["wickets"]=[{"kind":"caught"}]
        self.assertEqual(delivery_metrics(d)["bowler_wickets"],1)
    def test_extras_reconcile(self):
        with self.assertRaises(ValueError):
            delivery_metrics({"runs":{"batter":1,"extras":1,"total":2}})
        self.assertTrue((self.balls.batter_runs+self.balls.extra_runs==self.balls.total_runs).all())
    def test_innings_runs_reconcile(self):
        b=self.balls.groupby(["match_id","innings"]).total_runs.sum()
        for r in self.innings.itertuples():
            self.assertEqual(r.total_runs,b.get((r.match_id,r.innings),0)+r.pre_post_penalty_runs)
    def test_outcome_types(self):
        self.assertEqual(outcome_info({"outcome":{"result":"tie","eliminator":"A"}}),("A","eliminator"))
        self.assertEqual(outcome_info({"outcome":{"result":"no result"}}),("","no result"))
        self.assertEqual(self.t["team_summary"].wins.sum(),self.a["decided_matches"])
        self.assertEqual(self.t["team_summary"].matches.sum(),2*len(self.matches))
    def test_regular_only_leaders_and_rates(self):
        r=self.balls[~self.balls.super_over]
        self.assertEqual(self.t["batting_leaders"].runs.sum(),r.batter_runs.sum())
        self.assertEqual(self.t["bowling_leaders"].wickets.sum(),r.bowler_wickets.sum())
        self.assertEqual(self.t["phase_summary"].legal_balls.sum(),r.legal_ball.sum())
        self.assertEqual(self.t["season_summary"].matches.sum(),len(self.matches))
    def test_delivery_unique_keys(self):
        self.assertFalse(self.balls.duplicated(["match_id","innings","over_zero_based","delivery_sequence"]).any())
        self.assertTrue(self.balls.match_id.isin(self.matches.match_id).all())
if __name__=="__main__":
    unittest.main()
