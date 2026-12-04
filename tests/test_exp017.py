"""Pruebas sinteticas del evaluador prospectivo (EXP-017)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import exp017_evaluacion_prospectiva as e  # noqa: E402


class Evaluator(unittest.TestCase):
    def test_baselines(self):
        hist = [{"outcome": 1, "coups_prev10": 2.0}] * 10 + [{"outcome": 0, "coups_prev10": 0.0}] * 90
        b0, mh = e.baselines(hist, [{"coups_prev10": 0.0}, {"coups_prev10": 3.0}], hist)
        self.assertAlmostEqual(b0, 10.5 / 101)
        self.assertLess(mh[0], mh[1])

    def test_evaluate_perfect_ranking(self):
        ranking = {"A": 0.5, "B": 0.3, "C": 0.1, "D": 0.05}
        base = [{"pais": k, "ccode": str(i), "B0": "0.1", "MH": "0.1"} for i, k in enumerate("ABCD")]
        res = e.evaluate(2026, ranking, base, {0})
        self.assertEqual(res["auc_modelo"], 1.0)
        self.assertEqual(res["eventos"], 1)
        self.assertEqual(res["puestos_paises_con_golpe"], [(1, "A")])
        self.assertLess(res["brier"]["modelo"], 0.2)

    def test_frozen_files_match_rankings(self):
        for year in (2026, 2027):
            ranking = e.read_ranking(e.RANKINGS[year])
            import csv
            with open(e.BASELINES[year], encoding="utf-8") as f:
                names = {r["pais"] for r in csv.DictReader(f)}
            self.assertEqual(names, set(ranking))


if __name__ == "__main__":
    unittest.main()
