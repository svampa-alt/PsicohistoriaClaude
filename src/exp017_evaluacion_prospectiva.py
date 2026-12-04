"""EXP-017: baselines congelados y evaluador de los rankings prospectivos (EXP-014 y EXP-016).

1) `congelar`: calcula hoy, con datos hasta 2025, las probabilidades de los
   baselines para 2026 (B0 y MH) y 2027 (B0 y MH2) en los mismos paises de los
   rankings, y las guarda con hash. Asi la comparacion futura no depende de
   decisiones tomadas despues de ver los resultados.
2) `evaluar`: cuando exista el archivo de Powell & Thyne con el anio completo,
   calcula AUC, Brier contra B0 y MH, y el puesto de cada pais con golpe.
Solo biblioteca estandar (congelar necesita las fuentes locales de EXP-014).
"""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp005_build_panel as p5  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RANKINGS = {2026: ROOT / "data" / "exp014_ranking_2026.csv", 2027: ROOT / "data" / "exp016_ranking_2027.csv"}
BASELINES = {2026: ROOT / "data" / "exp017_baselines_2026.csv", 2027: ROOT / "data" / "exp017_baselines_2027.csv"}


def smoothed_rate(rows):
    return (sum(r["outcome"] for r in rows) + 0.5) / (len(rows) + 1.0)


def baselines(history, target_feats, mh_rows):
    """history: filas con outcome hasta 2025 (para B0); mh_rows: filas para ajustar MH/MH2;
    target_feats: filas objetivo con coups_prev10. Devuelve (b0, [mh...])."""
    b0 = smoothed_rate(history)
    mh = m.fit_logistic([[r["coups_prev10"]] for r in mh_rows], [r["outcome"] for r in mh_rows], m.RIDGE)
    return b0, [m.predict_logistic(mh, [r["coups_prev10"]]) for r in target_feats]


def evaluate(year, ranking, base, coup_codes):
    """ranking: {pais: p}; base: lista de dict(pais, ccode, B0, MH); coup_codes: set de ccode con intento en `year`."""
    rows = [b for b in base if b["pais"] in ranking]
    ys = [int(int(b["ccode"]) in coup_codes) for b in rows]
    preds = {"modelo": [ranking[b["pais"]] for b in rows], "B0": [float(b["B0"]) for b in rows],
             "MH": [float(b["MH"]) for b in rows]}
    order = sorted(ranking, key=lambda k: -ranking[k])
    pos = {k: i + 1 for i, k in enumerate(order)}
    return {"anio": year, "paises": len(rows), "eventos": sum(ys),
            "brier": {k: m.brier_score(v, ys) for k, v in preds.items()},
            "auc_modelo": m.auc(preds["modelo"], ys),
            "puestos_paises_con_golpe": sorted((pos[b["pais"]], b["pais"]) for b, y in zip(rows, ys) if y),
            "nota": "Un solo anio: resultado anecdotico; no hay IC por bloques con un bloque."}


def read_ranking(path):
    with open(path, encoding="utf-8", newline="") as f:
        return {r["pais"]: float(r["p_relativa"]) for r in csv.DictReader(f)}


def congelar():
    import exp011_evaluate as e11
    import exp014_ranking_2026 as r14
    import exp015_rezago2 as x15
    feats, _, _ = r14.build_target_rows(ROOT / "_fuentes" / "worldbank" / "NY.GDP.PCAP.KD_2020_2025.json")
    rows = e11.read_panel(ROOT / "data" / "exp011_panel.csv")
    rows2 = x15.lag2_rows(rows)
    out = {}
    for year, mh_rows in ((2026, rows), (2027, rows2)):
        ranking = read_ranking(RANKINGS[year])
        tgt = [r for r in feats if r["country"] in ranking]
        b0, mh = baselines(rows, tgt, mh_rows)
        with open(BASELINES[year], "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["pais", "ccode", "B0", "MH"])
            for r, p in zip(tgt, mh):
                w.writerow([r["country"], r["ccode"], format(b0, ".6f"), format(p, ".6f")])
        out[str(year)] = {"archivo": str(BASELINES[year].relative_to(ROOT)), "paises": len(tgt), "B0": b0,
                          "MH": "golpes previos t-10..t-1" if year == 2026 else "MH2: golpes previos t-11..t-2",
                          "sha256": hashlib.sha256(BASELINES[year].read_bytes()).hexdigest()}
    (ROOT / "research" / "EXP-017-baselines.json").write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n",
                                                              encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


def evaluar(year, pt_path):
    with open(pt_path, encoding="utf-8-sig", newline="") as f:
        pt = list(csv.DictReader(f))
    if not any(int(r["year"]) == year for r in pt):
        raise SystemExit(f"El archivo no tiene datos de {year}")
    codes = {p5.coup_code(r) for r in pt if int(r["year"]) == year}
    with open(BASELINES[year], encoding="utf-8", newline="") as f:
        base = list(csv.DictReader(f))
    res = evaluate(year, read_ranking(RANKINGS[year]), base, codes)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return res


def main():
    parser = argparse.ArgumentParser(description="EXP-017: evaluacion prospectiva")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("congelar")
    ev = sub.add_parser("evaluar")
    ev.add_argument("anio", type=int, choices=sorted(RANKINGS))
    ev.add_argument("powell_thyne", type=Path, help="CSV de Powell & Thyne con el anio completo")
    args = parser.parse_args()
    congelar() if args.cmd == "congelar" else evaluar(args.anio, args.powell_thyne)


if __name__ == "__main__":
    main()
