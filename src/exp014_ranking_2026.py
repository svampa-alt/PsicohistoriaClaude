"""EXP-014: ranking de riesgo de golpe para 2026 con el modelo congelado de EXP-013.

Juego estadistico, no prediccion. Usa solo datos hasta 2025. No modifica
src/exp013_modelo_congelado.py (su SHA-256 se verifica al correr).
Entrenamiento: todas las filas de data/exp011_panel.csv (1960-2025), como fija
la especificacion. Nivel: recalibracion con los errores de 2021-2025.
"""
import argparse
import csv
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp005_build_panel as p5  # noqa: E402
import exp006_build_panel as p6  # noqa: E402
import exp009_recalibracion as r9  # noqa: E402
import exp011_evaluate as e11  # noqa: E402
import exp013_modelo_congelado as c13  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FROZEN_SHA = "90c8aae09e9a9409"  # prefijo registrado en research/EXP-013-modelo-congelado.md
TARGET = 2026


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rank(entries):
    """entries: lista de (pais, p). Devuelve lista ordenada con puesto (empates comparten puesto)."""
    ordered = sorted(entries, key=lambda e: (-e[1], e[0]))
    out = []
    for i, (name, p) in enumerate(ordered):
        pos = i + 1 if i == 0 or p < ordered[i - 1][1] else out[-1]["puesto"]
        out.append({"puesto": pos, "pais": name, "p": p})
    return out


def frozen_forecast(train_rows, target_rows, window=c13.WINDOW):
    """Ajusta con todas las filas de entrenamiento, recalibra con los ultimos `window` anios
    y devuelve probabilidades para target_rows."""
    model = c13.fit(train_rows)
    last = max(r["year"] for r in train_rows)
    past = [r for r in train_rows if last - window < r["year"] <= last]
    z = lambda r: r9.logit(m.predict_logistic(model, [r[f] for f in c13.FEATURES]))  # noqa: E731
    offset = r9.fit_offset([z(r) for r in past], [r["outcome"] for r in past])
    return [m._sigmoid(z(r) + offset) for r in target_rows], offset, model


def build_target_rows(wb_path):
    """Construye las filas de 2026 con las reglas de EXP-006 y EXP-011 (datos de 2025)."""
    import pyreadr

    sources = {"powell_thyne": ROOT / "data" / "fuentes" / "powell_thyne_V2026.08.29.csv",
               "maddison2023": ROOT / "_fuentes" / "maddison2023" / "mpd2023_web.xlsx",
               "polity5": ROOT / "_fuentes" / "polity5" / "p5v2018.xls"}
    polity, gdp, coup_years, _, iso_of, _ = p5.load(sources)
    # Los golpes de 2026 NO se usan: solo t-10..t-1 = 2016..2025.
    coup_years = {k for k in coup_years if k[1] < TARGET}
    wb_raw = json.loads(Path(wb_path).read_text(encoding="utf-8"))[1]
    wb = {(x["countryiso3code"], int(x["date"])): float(x["value"]) for x in wb_raw if x["value"] is not None}
    gdp2, added = p6.extend_gdp(gdp, wb, iso_of, years=(2023, 2024, 2025))
    v = pyreadr.read_r(str(ROOT / "_fuentes" / "vdem16" / "vdem.RData"))["vdem"]
    v = v[(v.year >= 1958) & v.COWcode.notna()]
    vd6, vd11 = {}, {}
    for cow, year, cac, poly, mil, mob in zip(v.COWcode, v.year, v.v2cacamps, v.v2x_polyarchy,
                                               v.v2x_ex_military, v.v2cagenmob):
        key = (int(cow), int(year))
        nan = lambda a: None if a != a else float(a)  # noqa: E731
        vd6[key], vd11[key] = (nan(cac), nan(poly)), (nan(mil), nan(mob))
    saved = p6.YEAR_MAX
    p6.YEAR_MAX = TARGET
    try:
        units = p6.universe(polity)
    finally:
        p6.YEAR_MAX = saved
    rows, dropped = p6.build_rows(units, gdp2, added, vd6, coup_years)
    q05, q95 = p6.finish(rows)           # P con cuantiles de 1960-1989 (iguales a EXP-006)
    out = []
    for r in rows:
        if r["year"] != TARGET:
            continue
        mm = vd11.get((r["cow"], TARGET - 1))
        if mm is None or None in mm or any(math.isnan(x) for x in mm):
            continue
        out.append({**r, "mil_lag": mm[0], "mob_raw_lag": mm[1]})
    return out, (q05, q95), sources


def main():
    parser = argparse.ArgumentParser(description="EXP-014: ranking congelado 2026")
    parser.add_argument("--wb", type=Path, default=ROOT / "_fuentes" / "worldbank" / "NY.GDP.PCAP.KD_2020_2025.json")
    parser.add_argument("--out-csv", type=Path, default=ROOT / "data" / "exp014_ranking_2026.csv")
    parser.add_argument("--out-json", type=Path, default=ROOT / "research" / "EXP-014-ranking-2026.json")
    args = parser.parse_args()
    frozen = sha(ROOT / "src" / "exp013_modelo_congelado.py")
    if not frozen.startswith(FROZEN_SHA):
        raise SystemExit(f"El modelo congelado cambio ({frozen}); la prueba prospectiva no es valida")
    train = e11.read_panel(ROOT / "data" / "exp011_panel.csv")
    target, (q05, q95), sources = build_target_rows(args.wb)
    # movilizacion reescalada con los mismos cuantiles de entrenamiento que el panel de EXP-011
    with open(ROOT / "data" / "exp011_manifest.json", encoding="utf-8") as f:
        q = json.load(f)["cuantiles_v2cagenmob_entrenamiento"]
    for r in target:
        r["mob_lag"] = p6.clip((r["mob_raw_lag"] - q["q05"]) / (q["q95"] - q["q05"]))
    ps, offset, _ = frozen_forecast(train, target)
    ranking = rank([(r["country"], p) for r, p in zip(target, ps)])
    with open(args.out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["puesto", "pais", "p_relativa"])
        for e in ranking:
            w.writerow([e["puesto"], e["pais"], format(e["p"], ".6f")])
    out = {"experimento": "EXP-014", "fecha": "2026-11-30", "anio_objetivo": TARGET,
           "naturaleza": "juego estadistico: ranking de riesgo relativo, no prediccion",
           "modelo": "EXP-013 MXm_r5 congelado", "sha256_modelo_congelado": frozen,
           "sha256_ranking_csv": sha(args.out_csv),
           "sha256_fuentes": {"wb_2020_2025": sha(args.wb), "panel_entrenamiento": sha(ROOT / "data" / "exp011_panel.csv")},
           "entrenamiento": {"filas": len(train), "anios": [min(r["year"] for r in train), max(r["year"] for r in train)]},
           "desplazamiento_recalibracion": offset, "paises_rankeados": len(ranking),
           "p_media": sum(ps) / len(ps), "cuantiles_P_entrenamiento": [q05, q95]}
    args.out_json.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    for e in ranking[:15]:
        print(e["puesto"], e["pais"], round(e["p"], 4))


if __name__ == "__main__":
    main()
