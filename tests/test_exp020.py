"""Pruebas sinteticas de EXP-020 (sin datos reales de COW)."""
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp020_nmc as n  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Nmc(unittest.TestCase):
    def test_percentiles_ties(self):
        self.assertEqual(n.percentiles({"a": 1, "b": 2, "c": 2, "d": 5}), {"a": 0.0, "b": 0.5, "c": 0.5, "d": 1.0})
        self.assertEqual(n.percentiles({"a": 3}), {"a": 0.5})

    def test_features_missing_and_units(self):
        rows = [{"ccode": "1", "year": "2000", "milex": "100", "milper": "10", "tpop": "1000"},
                {"ccode": "2", "year": "2000", "milex": "50", "milper": "-9", "tpop": "1000"},
                {"ccode": "3", "year": "2000", "milex": "10", "milper": "1", "tpop": "100"},
                {"ccode": "4", "year": "2000", "milex": "10", "milper": "1", "tpop": "-9"}]
        f = n.nmc_features(rows)
        self.assertEqual(set(f), {(1, 2000), (3, 2000)})
        # percentil sobre todos los que tienen gasto (1, 2, 3): 1 tiene 0.1, 2 tiene 0.05, 3 tiene 0.1
        self.assertEqual(f[(1, 2000)][0], 0.75)
        self.assertAlmostEqual(f[(1, 2000)][1], math.log(11))

    def test_lag_and_drop(self):
        rows = [{"entity": "A", "year": 2001}, {"entity": "A", "year": 2002}]
        kept = n.add_nmc(rows, {("A", 2001): 7, ("A", 2002): 7}, {(7, 2000): (0.3, 1.2)})
        self.assertEqual(len(kept), 1)
        self.assertEqual((kept[0]["year"], kept[0]["milex_lag"], kept[0]["milper_lag"]), (2001, 0.3, 1.2))

    def test_evaluate(self):
        rng = random.Random(20)
        rows = synthetic_panel(years=range(1970, 2024))
        for r in rows:
            r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
            r["milex_lag"], r["milper_lag"] = rng.random(), rng.random()
        out = n.evaluate(rows, 1990, 2023, reps=10)
        self.assertEqual(set(out["modelos"]), set(n.REPORT))
        self.assertEqual(set(n.hypotheses(out)), {"N1_brier", "N2_auc", "N3_vs_B0_y_MH"})


if __name__ == "__main__":
    unittest.main()
