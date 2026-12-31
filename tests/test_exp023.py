"""Pruebas sinteticas de EXP-023."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp009_recalibracion as r9  # noqa: E402
import exp023_nivel_adaptativo as a  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


def panel(seed=23):
    rng = random.Random(seed)
    rows = synthetic_panel(years=range(1970, 2026))
    for r in rows:
        r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
    return rows


class AdaptiveLevel(unittest.TestCase):
    def test_equal_weights_match_exp009(self):
        rng = random.Random(1)
        z = [rng.gauss(-3, 1) for _ in range(300)]
        y = [int(rng.random() < 0.08) for _ in z]
        self.assertAlmostEqual(a.fit_weighted_offset(z, y, [1.0] * len(z)), r9.fit_offset(z, y), places=9)

    def test_year_weight_half_life(self):
        self.assertAlmostEqual(a.year_weight(2019, 2020), 1.0)
        self.assertAlmostEqual(a.year_weight(2017, 2020), 0.5)
        self.assertAlmostEqual(a.year_weight(2015, 2020), 0.25)

    def test_recent_errors_weigh_more(self):
        # anio viejo sin eventos, anio reciente con muchos: la version ponderada sube mas el nivel
        z = [-3.0] * 200
        y = [0] * 100 + [1] * 20 + [0] * 80
        w_eq = [1.0] * 200
        w_ew = [0.25] * 100 + [1.0] * 100
        self.assertGreater(a.fit_weighted_offset(z, y, w_ew), a.fit_weighted_offset(z, y, w_eq))

    def test_no_leakage_from_target_year(self):
        rows = panel()
        test, preds, off = a.predictions(rows)
        for r in rows:
            if r["year"] == 2025:
                r["outcome"] = 1
        _, _, off2 = a.predictions(rows)
        self.assertAlmostEqual(off["MXm_ew"][2025], off2["MXm_ew"][2025], places=12)
        self.assertAlmostEqual(off["MXm_r3"][2025], off2["MXm_r3"][2025], places=12)

    def test_evaluate_and_hypotheses(self):
        test, preds, off = a.predictions(panel())
        full = a.evaluate(test, preds, 1990, 2025, reps=10)
        recent = a.evaluate(test, preds, 2020, 2025, reps=10)
        self.assertEqual(set(full["modelos"]), set(a.MODELS))
        self.assertEqual(set(a.hypotheses(full, recent)),
                         {"A1_brecha_2020_2025", "A2_no_inferior_1990_2025", "A3_vs_B0_y_MH"})
        self.assertEqual(set(a.per_year(test, preds, off)), set(range(2016, 2026)))


if __name__ == "__main__":
    unittest.main()
