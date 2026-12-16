"""Pruebas sinteticas de EXP-019."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp019_inicio_conflicto as o  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Onset(unittest.TestCase):
    def test_onset_years(self):
        rows = [{"gwno_a": "340", "year": "2000", "onset2": "1"}, {"gwno_a": "100", "year": "2001", "onset2": "0"}]
        self.assertEqual(o.onset_years(rows), {(345, 2000)})

    def test_build_lags_and_cutoff(self):
        rows = [{"entity": "A", "year": y, "outcome": 0} for y in range(2015, 2026)]
        cow = {("A", y): 1 for y in range(2015, 2026)}
        out = o.build(rows, cow, {(1, 2020)}, {(1, 2018), (1, 2019), (1, 2020)})
        by = {r["year"]: r for r in out}
        self.assertEqual(max(by), 2024)
        self.assertEqual(by[2020]["outcome"], 1)
        self.assertEqual(by[2020]["conf_prev10"], 2.0)   # 2020 no cuenta para si mismo
        self.assertEqual(by[2021]["conf_prev10"], 3.0)

    def test_evaluate(self):
        rng = random.Random(8)
        rows = synthetic_panel(years=range(1970, 2015))
        for r in rows:
            r["mil_lag"], r["mob_lag"], r["conf_prev10"] = rng.random(), rng.random(), float(rng.randint(0, 3))
        test, models, eps = o.evaluate(rows, reps=10)
        self.assertEqual(set(models), {"B0", "MHo", "MHo_c", "MO", "MO_c"})
        self.assertEqual(len(eps), sum(r["outcome"] for r in test))


if __name__ == "__main__":
    unittest.main()
