"""Pruebas sinteticas del modelo congelado de EXP-013."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp013_modelo_congelado as c  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


def panel():
    rng = random.Random(11)
    rows = synthetic_panel(years=range(1970, 2010))
    for r in rows:
        r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
    return rows


class Frozen(unittest.TestCase):
    def test_spec_is_frozen(self):
        self.assertEqual(c.FEATURES, ("E", "P", "I", "loggdp_lag", "coups_prev10", "mil_lag", "mob_lag"))
        self.assertEqual(c.WINDOW, 5)

    def test_predictions_and_no_leak(self):
        rows = panel()
        test, preds = c.predictions(rows, test_start=1990)
        self.assertEqual(set(preds), {"B0", "MH", "MXm", "MXm_c", "MXm_r5"})
        flipped = [dict(r, outcome=1 - r["outcome"]) if r["year"] >= 1997 else dict(r) for r in rows]
        test2, preds2 = c.predictions(flipped, test_start=1990)
        idx = [i for i, r in enumerate(test) if r["year"] <= 1997]
        for k in preds:
            self.assertEqual([preds[k][i] for i in idx], [preds2[k][i] for i in idx], k)

    def test_summary(self):
        test, preds = c.predictions(panel(), test_start=1990)
        out = c.summarize(test, preds, 1990, 2009, reps=20)
        self.assertIn("ic95_vs_MXm_c", out["modelos"]["MXm_r5"])


if __name__ == "__main__":
    unittest.main()
