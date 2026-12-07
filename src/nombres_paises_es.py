"""Genera data/nombres_paises_es.json: nombre del panel (fuente, en ingles) -> nombre en espanol.

Usa la tabla CLDR del paquete countrycode a partir del codigo COW de cada pais, con
correcciones manuales para Estados historicos. Se corre una vez; la demo lee el JSON
con la biblioteca estandar.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OVERRIDES = {"USSR": "URSS", "Czechoslovakia": "Checoslovaquia", "Yugoslavia": "Yugoslavia",
             "Serbia": "Serbia", "Serbia and Montenegro": "Serbia y Montenegro",
             "Vietnam North": "Vietnam del Norte", "Vietnam South": "Vietnam del Sur",
             "Yemen North": "Yemen del Norte", "Yemen South": "Yemen del Sur",
             "Germany West": "Alemania Occidental", "Germany East": "Alemania Oriental",
             "Sudan-North": "Sudán", "Cote D'Ivoire": "Costa de Marfil"}


def main():
    import countrycode as cc
    names = {}
    for path in ("data/exp011_panel.csv", "data/exp006_panel.csv"):
        with open(ROOT / path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                names.setdefault(r["country"], int(r["cow"]))
    keys = sorted(names)
    es = cc.countrycode([names[k] for k in keys], origin="cown", destination="cldr.name.es")
    out = {k: OVERRIDES.get(k) or e or k for k, e in zip(keys, es)}
    (ROOT / "data" / "nombres_paises_es.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n",
                                                          encoding="utf-8")
    print(len(out), {k: v for k, v in out.items() if k in OVERRIDES or k.startswith(("Congo", "Korea", "Cote", "Myanmar", "Bosnia"))})


if __name__ == "__main__":
    main()
