"""EXP-020: peso material de los militares (COW NMC v7) como predictor de golpes
(research/EXP-020-preregistro.md).

Solo biblioteca estandar. Los valores de NMC no se escriben en ningun archivo publico:
solo se publican metricas agregadas (condiciones de uso de COW).
"""
import argparse
import csv
import io
import json
import math
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp007_interacciones as x  # noqa: E402
import exp011_evaluate as e11  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BASE = e11.SPECS["MXm"]
NMC = ("milex_lag", "milper_lag")
SPECS = {"MXm": BASE, "MXmn": BASE + NMC}
EXPLORATORY = {"MXm_milex": BASE + ("milex_lag",), "MXm_milper": BASE + ("milper_lag",),
               "MXsn": tuple(f for f in BASE if f != "mil_lag") + NMC}
REPORT = ("B0", "MH", "MXm_c", "MXmn_c", "MXm_milex_c", "MXm_milper_c", "MXsn_c")
EXPLORATORY_C = {k + "_c" for k in EXPLORATORY}
TEST_END = 2023


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if f == -9 else f


def percentiles(values):
    """values: dict clave -> valor. Percentil 0..1 con rango medio para empates."""
    items = sorted(values.items(), key=lambda kv: kv[1])
    n = len(items)
    out, i = {}, 0
    while i < n:
        j = i
        while j + 1 < n and items[j + 1][1] == items[i][1]:
            j += 1
        mid = (i + j) / 2
        for k in range(i, j + 1):
            out[items[k][0]] = 0.5 if n == 1 else mid / (n - 1)
        i = j + 1
    return out


def nmc_features(rows):
    """rows: filas de NMC. Devuelve {(ccode, anio): (milex_pct, milper_log)} con ambos datos."""
    per_year = defaultdict(dict)
    milper = {}
    for r in rows:
        cc, year = int(r["ccode"]), int(r["year"])
        pop, mx, mp = _num(r["tpop"]), _num(r["milex"]), _num(r["milper"])
        if not pop or pop <= 0:
            continue
        if mx is not None and mx >= 0:
            per_year[year][cc] = mx / pop
        if mp is not None and mp >= 0:
            milper[(cc, year)] = math.log(1 + 1000 * mp / pop)
    out = {}
    for year, vals in per_year.items():
        for cc, pct in percentiles(vals).items():
            if (cc, year) in milper:
                out[(cc, year)] = (pct, milper[(cc, year)])
    return out


def add_nmc(rows, cow_of, feats):
    """Agrega las variables de t-1 y devuelve solo las filas con ambos datos."""
    kept = []
    for r in rows:
        v = feats.get((cow_of[(r["entity"], r["year"])], r["year"] - 1))
        if v is not None:
            r["milex_lag"], r["milper_lag"] = v
            kept.append(r)
    return kept


def read_nmc(path):
    outer = zipfile.ZipFile(path)
    inner_name = next(n for n in outer.namelist() if n.endswith("abridged.zip") and "__MACOSX" not in n)
    inner = zipfile.ZipFile(io.BytesIO(outer.read(inner_name)))
    name = next(n for n in inner.namelist() if n.endswith(".csv"))
    return list(csv.DictReader(io.TextIOWrapper(inner.open(name), encoding="utf-8")))


def evaluate(rows, lo, hi, reps=m.BOOT_REPS):
    test, preds = x.fit_predict(rows, specs={**SPECS, **EXPLORATORY})
    base = m.run_models(rows, exploratory=False)["predictions"]
    preds["B0"], preds["MH"] = base["B0"], base["MH"]
    idx = [i for i, r in enumerate(test) if lo <= r["year"] <= hi]
    ys = [test[i]["outcome"] for i in idx]
    years = [test[i]["year"] for i in idx]
    p = {k: [v[i] for i in idx] for k, v in preds.items()}
    out = {"n": len(ys), "eventos": sum(ys), "modelos": {}}
    for k in REPORT:
        e = {"brier": m.brier_score(p[k], ys), "auc": m.auc(p[k], ys), "p_media": sum(p[k]) / len(ys),
             "tipo": "exploratorio" if k in EXPLORATORY_C else "preespecificado"}
        for ref in ("B0", "MH", "MXm_c"):
            if ref != k:
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(p[k], p[ref], ys, years, reps)
        out["modelos"][k] = e
    out["dAUC"] = m.auc(p["MXmn_c"], ys) - m.auc(p["MXm_c"], ys)
    out["ic95_dAUC"] = x.block_bootstrap_auc_delta(p["MXmn_c"], p["MXm_c"], ys, years, reps)
    return out


def hypotheses(full):
    c = full["modelos"]["MXmn_c"]
    return {"N1_brier": {"delta": c["brier"] - full["modelos"]["MXm_c"]["brier"], "ic95": c["ic95_vs_MXm_c"],
                         "cumplida": c["ic95_vs_MXm_c"][1] < 0},
            "N2_auc": {"delta": full["dAUC"], "ic95": full["ic95_dAUC"], "cumplida": full["ic95_dAUC"][0] > 0},
            "N3_vs_B0_y_MH": {"ic95_vs_B0": c["ic95_vs_B0"], "ic95_vs_MH": c["ic95_vs_MH"],
                              "cumplida": c["ic95_vs_B0"][1] < 0 and c["ic95_vs_MH"][1] < 0}}


def main():
    parser = argparse.ArgumentParser(description="EXP-020: COW NMC")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--nmc", type=Path, default=ROOT / "_fuentes" / "cow" / "NMCv7.zip")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-020-results.json")
    args = parser.parse_args()
    rows = e11.read_panel(args.panel)
    with open(args.panel, encoding="utf-8", newline="") as f:
        cow_of = {(r["country"], int(r["year"])): int(r["cow"]) for r in csv.DictReader(f)}
    n_all, ev_all = len(rows), sum(r["outcome"] for r in rows)
    kept = [r for r in add_nmc(rows, cow_of, nmc_features(read_nmc(args.nmc))) if r["year"] <= TEST_END]
    ids = {id(r) for r in kept}
    dropped = [r for r in rows if id(r) not in ids and r["year"] <= TEST_END]
    train = [r for r in kept if r["year"] < m.TEST_START]
    model = m.fit_logistic([[r[f] for f in SPECS["MXmn"]] for r in train], [r["outcome"] for r in train], m.RIDGE)
    full, recent = evaluate(kept, 1990, TEST_END), evaluate(kept, 2014, TEST_END)
    sample = {"filas_panel_1960_2025": n_all, "golpes_panel_1960_2025": ev_all,
              "filas_con_nmc_1960_2023": len(kept), "golpes_con_nmc": sum(r["outcome"] for r in kept),
              "filas_sin_nmc_1960_2023": len(dropped), "golpes_sin_nmc": sum(r["outcome"] for r in dropped)}
    out = {"experimento": "EXP-020", "preregistro": "research/EXP-020-preregistro.md",
           "fuente": "COW NMC v7 (sin redistribuir valores; solo agregados)", "muestra": sample,
           "coeficientes_MXmn_estandarizados": dict(zip(("intercepto",) + SPECS["MXmn"], model["beta"])),
           "hipotesis": hypotheses(full), "1990_2023": full, "2014_2023": recent}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f = lambda ci: f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"  # noqa: E731
    print(json.dumps(sample, indent=1))
    for name, w in (("1990-2023", full), ("2014-2023", recent)):
        print(f"\n== {name}: {w['n']} obs, {w['eventos']} eventos")
        for k, e in w["modelos"].items():
            print(f"  {k:<13} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f}  "
                  + "  ".join(f"vs{r} {f(e['ic95_vs_' + r])}" for r in ("B0", "MH", "MXm_c") if "ic95_vs_" + r in e))
        print(f"  dAUC {w['dAUC']:+.3f} {[round(v, 3) for v in w['ic95_dAUC']]}")
    print(json.dumps(out["hipotesis"], indent=1)); print(json.dumps(out["coeficientes_MXmn_estandarizados"], indent=1))


if __name__ == "__main__":
    main()
