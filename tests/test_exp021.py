"""Pruebas sinteticas de EXP-021."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp021_calibracion as c  # noqa: E402
import exp013_modelo_congelado as f13  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Calibration(unittest.TestCase):
    def test_oe_ratio(self):
        out = c.oe_ratio_ci([0.5, 0.5, 0.25, 0.25], [1, 0, 1, 0], [1, 1, 2, 2], reps=50)
        self.assertEqual(out["observados"], 2)
        self.assertAlmostEqual(out["o_e"], 2 / 1.5)
        self.assertLessEqual(out["ic95"][0], out["ic95"][1])

    def test_perfect_calibration_ci_contains_one(self):
        rng = random.Random(3)
        ps = [0.1] * 2000
        ys = [int(rng.random() < 0.1) for _ in ps]
        years = [i % 20 for i in range(len(ps))]
        lo, hi = c.oe_ratio_ci(ps, ys, years, reps=200)["ic95"]
        self.assertLess(lo, 1.0)
        self.assertGreater(hi, 1.0)

    def test_diagnose(self):
        rng = random.Random(21)
        rows = synthetic_panel(years=range(1970, 2026))
        for r in rows:
            r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
        test, preds = f13.predictions(rows)
        out = c.diagnose(test, preds, 1990, 2025, reps=10)
        self.assertEqual(set(out["modelos"]), set(c.MODELS))
        self.assertEqual(len(out["modelos"]["MXm_r5"]["quintiles"]), 5)


if __name__ == "__main__":
    unittest.main()
