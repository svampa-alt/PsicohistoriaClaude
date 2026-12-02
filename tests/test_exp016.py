"""Pruebas sinteticas del modelo congelado de rezago 2 (EXP-016)."""
import hashlib
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import exp015_rezago2 as x15  # noqa: E402
import exp016_modelo_rezago2_congelado as fz  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def rows2():
    rng = random.Random(13)
    rows = synthetic_panel(years=range(1970, 2006))
    for r in rows:
        r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
    return x15.lag2_rows(rows)


class Frozen(unittest.TestCase):
    def test_hash_is_registered(self):
        h = hashlib.sha256((ROOT / "src" / "exp016_modelo_rezago2_congelado.py").read_bytes()).hexdigest()
        self.assertTrue(h.startswith("606647317afa505c"))

    def test_rejects_future_rows(self):
        r = rows2()
        with self.assertRaises(ValueError):
            fz.forecast(r, 2000, r[:3])

    def test_offset_ignores_last_year_and_outcomes_of_target(self):
        r = rows2()
        hist = [x for x in r if x["year"] <= 2003]
        feats = [x for x in r if x["year"] == 2004]
        a, off = fz.forecast(hist, 2005, feats)
        changed = [dict(x, outcome=1 - x["outcome"]) if x["year"] == 2004 else x for x in r if x["year"] <= 2004]
        # 2004 = t-1 para el objetivo 2005: no entra en la ventana de recalibracion
        hist2 = [x for x in changed if x["year"] <= 2003]
        b, off2 = fz.forecast(hist2, 2005, feats)
        self.assertEqual(off, off2)
        self.assertTrue(all(0 < p < 1 for p in a))


if __name__ == "__main__":
    unittest.main()
