"""Pruebas sinteticas de EXP-022 (sin datos reales del Banco Mundial)."""
import math
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp022_inflacion as i  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Inflation(unittest.TestCase):
    def test_slog(self):
        self.assertAlmostEqual(i.slog(9), math.log(10))
        self.assertAlmostEqual(i.slog(-9), -math.log(10))
        self.assertEqual(i.slog(0), 0.0)

    def test_lag_and_impute_with_train_median(self):
        rows = [{"ccode": 1, "year": 1980}, {"ccode": 1, "year": 1981}, {"ccode": 1, "year": 1982},
                {"ccode": 1, "year": 1995}]
        infl = {("AAA", 1979): 0.0, ("AAA", 1980): 99.0, ("AAA", 1994): 1000.0}
        med = i.add_inflation(rows, {1: "AAA"}, infl, test_start=1990)
        self.assertAlmostEqual(med, math.log(100) / 2)  # mediana de 0 y log(100); 1994 no cuenta
        self.assertEqual(rows[2]["infl_na_lag"], 1.0)
        self.assertAlmostEqual(rows[2]["infl_lag"], med)
        self.assertEqual((rows[1]["infl_alta_lag"], rows[0]["infl_alta_lag"]), (1.0, 0.0))
        self.assertAlmostEqual(rows[3]["infl_lag"], math.log(1001))

    def test_evaluate(self):
        rng = random.Random(22)
        rows = synthetic_panel(years=range(1970, 2026))
        for r in rows:
            r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
            r["infl_lag"], r["infl_na_lag"], r["infl_alta_lag"] = rng.random() * 3, float(rng.random() < .1), float(rng.random() < .1)
        out = i.evaluate(rows, 1990, 2025, reps=10)
        self.assertEqual(set(out["modelos"]), set(i.REPORT))
        self.assertEqual(set(i.hypotheses(out)), {"I1_brier", "I2_auc", "I3_vs_B0_y_MH"})


if __name__ == "__main__":
    unittest.main()
