"""Pruebas sinteticas de EXP-015."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp015_rezago2 as x  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


def panel():
    rng = random.Random(9)
    rows = synthetic_panel(years=range(1970, 2008))
    for r in rows:
        r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
    return rows


class Lag2(unittest.TestCase):
    def test_shift(self):
        rows = panel()
        by = {(r["entity"], r["year"]): r for r in rows}
        r2 = x.lag2_rows(rows)
        s = next(r for r in r2 if r["year"] == 1995)
        self.assertEqual(s["E"], by[(s["entity"], 1994)]["E"])
        self.assertEqual(s["outcome"], by[(s["entity"], 1995)]["outcome"])
        self.assertEqual(min(r["year"] for r in r2), 1971)

    def test_no_leak_of_previous_year_outcome(self):
        rows = panel()
        r2 = x.lag2_rows(rows)
        test, p = x.predict(r2, test_start=1990)
        flipped = [dict(r, outcome=1 - r["outcome"]) if r["year"] == 1999 else dict(r) for r in r2]
        test2, p2 = x.predict(flipped, test_start=1990)
        i2000 = [i for i, r in enumerate(test) if r["year"] == 2000]
        # el offset de 2000 usa solo 1994-1998: cambiar 1999 no lo afecta
        self.assertEqual([p["MXm2_r5"][i] for i in i2000], [p2["MXm2_r5"][i] for i in i2000])

    def test_evaluate(self):
        out = x.evaluate(panel(), reps=10)
        self.assertEqual(set(out["modelos"]), {"B0", "MH2", "MXm2", "MXm2_r5", "MH", "MXm_r5_rezago1"})


if __name__ == "__main__":
    unittest.main()
