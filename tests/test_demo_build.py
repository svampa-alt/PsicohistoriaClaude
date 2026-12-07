"""Pruebas sinteticas del generador de la demo."""
import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import demo_build as d  # noqa: E402
from test_exp003 import synthetic_panel  # noqa: E402


class Demo(unittest.TestCase):
    def test_build_and_render(self):
        rng = random.Random(2)
        rows = synthetic_panel(years=range(1970, 2026))
        for r in rows:
            r["mil_lag"], r["mob_lag"] = rng.random(), rng.random()
        demo = d.build(rows, reps=10)
        self.assertEqual(list(demo["modelos"]), list(d.ORDER))
        self.assertEqual(demo["modelos"]["MXm_r5"]["tipo"], "exploratorio")
        one = next(iter(demo["countries"].values()))
        self.assertEqual(len(one["years"]), len(one["MX"]))
        html = d.render("<script>const D = " + d.PLACEHOLDER + ";</script>", {"x": "</script>"})
        self.assertNotIn(d.PLACEHOLDER, html)
        with self.assertRaises(ValueError):
            d.render("<html></html>", {})

    def test_rankings_are_read_as_published(self):
        rk = d.load_rankings(top=5)
        for r in rk:
            self.assertEqual([x["puesto"] for x in r["top"]], sorted(x["puesto"] for x in r["top"]))
            self.assertEqual(len(r["top"]), 5)

    def test_annual_series(self):
        rows = [{"year": 2000, "outcome": 1}, {"year": 2000, "outcome": 0}, {"year": 2001, "outcome": 0}]
        test = [{"year": 2001}]
        preds = {"B0": [0.1], "MH": [0.2], "MXm_c": [0.05]}
        a = d.annual_series(rows, test, preds)
        self.assertEqual(a[0], {"anio": 2000, "tasa": 0.5, "n": 2})
        self.assertEqual(a[1]["MXm_c"], 0.05)

    def test_template_is_bilingual(self):
        tpl = (Path(__file__).resolve().parents[1] / "docs" / "_plantilla_v2.html").read_text(encoding="utf-8")
        self.assertIn('id="lang"', tpl)
        self.assertGreater(tpl.count("data-en="), 40)
        self.assertNotIn("const L = (es, en)", tpl)   # no pisar la constante L del grafico

    def test_spanish_names(self):
        names = d.load_spanish_names({"Argentina", "Algeria", "USSR", "Inexistente"})
        self.assertEqual(names.get("Algeria"), "Argelia")
        self.assertEqual(names.get("USSR"), "URSS")
        self.assertNotIn("Argentina", names)      # igual en ambos idiomas: no se repite
        self.assertNotIn("Inexistente", names)

    def test_template_has_placeholder(self):
        tpl = (Path(__file__).resolve().parents[1] / "docs" / "_plantilla_v2.html").read_text(encoding="utf-8")
        self.assertIn(d.PLACEHOLDER, tpl)


if __name__ == "__main__":
    unittest.main()
