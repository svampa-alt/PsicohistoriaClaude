"""Pruebas sinteticas de EXP-014."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp014_ranking_2026 as r  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Ranking(unittest.TestCase):
    def test_rank_ties_and_order(self):
        out = r.rank([("B", 0.2), ("A", 0.2), ("C", 0.5), ("D", 0.1)])
        self.assertEqual([(e["puesto"], e["pais"]) for e in out], [(1, "C"), (2, "A"), (2, "B"), (4, "D")])

    def test_frozen_forecast_uses_only_training(self):
        rng = random.Random(4)
        rows = synthetic_panel(years=range(1970, 2001))
        for x in rows:
            x["mil_lag"], x["mob_lag"] = rng.random(), rng.random()
        train = [x for x in rows if x["year"] <= 1999]
        target = [x for x in rows if x["year"] == 2000]
        a, off, _ = r.frozen_forecast(train, target)
        flipped = [dict(x, outcome=1 - x["outcome"]) for x in target]
        b, off2, _ = r.frozen_forecast(train, flipped)
        self.assertEqual(a, b)
        self.assertEqual(off, off2)
        self.assertTrue(all(0 < p < 1 for p in a))

    def test_frozen_hash_matches(self):
        self.assertTrue(r.sha(r.ROOT / "src" / "exp013_modelo_congelado.py").startswith(r.FROZEN_SHA))


if __name__ == "__main__":
    unittest.main()
