"""Pruebas sinteticas de EXP-018."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp018_conflicto as c  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Conflict(unittest.TestCase):
    def test_parse_and_years(self):
        self.assertEqual(c.parse_codes("625, 626"), [625, 626])
        self.assertEqual(c.parse_codes("340"), [345])
        acd = [{"year": "2000", "gwno_loc": "100, 101", "intensity_level": "1"},
               {"year": "2001", "gwno_loc": "100", "intensity_level": "2"}]
        active, war = c.conflict_years(acd)
        self.assertEqual(active, {(100, 2000), (101, 2000), (100, 2001)})
        self.assertEqual(war, {(100, 2001)})

    def test_lagged(self):
        rows = [{"entity": "A", "year": 2001}, {"entity": "A", "year": 2002}]
        c.add_conflict(rows, {("A", 2001): 100, ("A", 2002): 100}, {(100, 2000)}, {(100, 2001)})
        self.assertEqual((rows[0]["conf_lag"], rows[0]["war_lag"]), (1.0, 0.0))
        self.assertEqual((rows[1]["conf_lag"], rows[1]["war_lag"]), (0.0, 1.0))

    def test_evaluate(self):
        rng = random.Random(21)
        rows = synthetic_panel(years=range(1970, 2026))
        for r in rows:
            r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
            r["conf_lag"], r["war_lag"] = float(rng.random() < .2), float(rng.random() < .05)
        out = c.evaluate(rows, 1990, 2025, reps=10)
        self.assertEqual(set(out["modelos"]), set(c.REPORT))


if __name__ == "__main__":
    unittest.main()
