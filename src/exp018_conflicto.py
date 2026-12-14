"""EXP-018: conflicto armado (UCDP v26.1) como predictor de golpes (research/EXP-018-preregistro.md).

Solo biblioteca estandar (lee el zip de UCDP con zipfile/csv).
"""
import argparse
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp007_interacciones as x  # noqa: E402
import exp011_evaluate as e11  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GW_TO_COW = {340: 345, 678: 679, 260: 255}
BASE = e11.SPECS["MXm"]
SPECS = {"MXm": BASE, "MXmc": BASE + ("conf_lag", "war_lag")}
EXPLORATORY = {"MXm_conf": BASE + ("conf_lag",), "MXm_war": BASE + ("war_lag",)}
REPORT = ("B0", "MH", "MXm_c", "MXmc_c", "MXm_conf_c", "MXm_war_c")


def parse_codes(field):
    out = []
    for part in str(field).replace(";", ",").split(","):
        part = part.strip()
        if part.isdigit():
            gw = int(part)
            out.append(GW_TO_COW.get(gw, gw))
    return out


def conflict_years(rows):
    """rows: filas del ACD. Devuelve (activos, guerras) como sets de (cow, anio)."""
    active, war = set(), set()
    for r in rows:
        year = int(r["year"])
        for cow in parse_codes(r["gwno_loc"]):
            active.add((cow, year))
            if str(r["intensity_level"]).strip() == "2":
                war.add((cow, year))
    return active, war


def add_conflict(rows, cow_of, active, war):
    for r in rows:
        cow = cow_of[(r["entity"], r["year"])]
        r["conf_lag"] = float((cow, r["year"] - 1) in active)
        r["war_lag"] = float((cow, r["year"] - 1) in war)
    return rows


def read_acd(path):
    z = zipfile.ZipFile(path)
    name = next(n for n in z.namelist() if n.endswith(".csv"))
    return list(csv.DictReader(io.TextIOWrapper(z.open(name), encoding="utf-8")))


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
             "tipo": "exploratorio" if k in ("MXm_conf_c", "MXm_war_c") else "preespecificado"}
        for ref in ("B0", "MH", "MXm_c"):
            if ref != k:
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(p[k], p[ref], ys, years, reps)
        out["modelos"][k] = e
    out["dAUC"] = m.auc(p["MXmc_c"], ys) - m.auc(p["MXm_c"], ys)
    out["ic95_dAUC"] = x.block_bootstrap_auc_delta(p["MXmc_c"], p["MXm_c"], ys, years, reps)
    return out


def main():
    parser = argparse.ArgumentParser(description="EXP-018: conflicto armado")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--acd", type=Path, default=ROOT / "_fuentes" / "ucdp" / "ucdp-prio-acd-261-csv.zip")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-018-results.json")
    args = parser.parse_args()
    rows = e11.read_panel(args.panel)
    with open(args.panel, encoding="utf-8", newline="") as f:
        cow_of = {(r["country"], int(r["year"])): int(r["cow"]) for r in csv.DictReader(f)}
    active, war = conflict_years(read_acd(args.acd))
    add_conflict(rows, cow_of, active, war)
    train = [r for r in rows if r["year"] < m.TEST_START]
    model = m.fit_logistic([[r[f] for f in SPECS["MXmc"]] for r in train], [r["outcome"] for r in train], m.RIDGE)
    full, recent = evaluate(rows, 1990, 2025), evaluate(rows, 2020, 2025)
    c = full["modelos"]["MXmc_c"]
    hyp = {"K1_brier": {"delta": c["brier"] - full["modelos"]["MXm_c"]["brier"], "ic95": c["ic95_vs_MXm_c"],
                        "cumplida": c["ic95_vs_MXm_c"][1] < 0},
           "K2_auc": {"delta": full["dAUC"], "ic95": full["ic95_dAUC"], "cumplida": full["ic95_dAUC"][0] > 0},
           "K3_vs_B0_y_MH": {"ic95_vs_B0": c["ic95_vs_B0"], "ic95_vs_MH": c["ic95_vs_MH"],
                             "cumplida": c["ic95_vs_B0"][1] < 0 and c["ic95_vs_MH"][1] < 0}}
    stats = {"paises_anio_con_conflicto_t1": sum(r["conf_lag"] for r in rows),
             "paises_anio_con_guerra_t1": sum(r["war_lag"] for r in rows),
             "tasa_golpe_con_conflicto": sum(r["outcome"] for r in rows if r["conf_lag"]) / max(1, sum(1 for r in rows if r["conf_lag"])),
             "tasa_golpe_sin_conflicto": sum(r["outcome"] for r in rows if not r["conf_lag"]) / sum(1 for r in rows if not r["conf_lag"])}
    out = {"experimento": "EXP-018", "preregistro": "research/EXP-018-preregistro.md",
           "fuente": "UCDP/PRIO ACD v26.1 (CC BY 4.0)", "descriptivo_panel": stats,
           "coeficientes_MXmc_estandarizados": dict(zip(("intercepto",) + SPECS["MXmc"], model["beta"])),
           "hipotesis": hyp, "1990_2025": full, "2020_2025": recent}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f = lambda ci: f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"  # noqa: E731
    print(json.dumps(stats, indent=1))
    for name, w in (("1990-2025", full), ("2020-2025", recent)):
        print(f"\n== {name}: {w['n']} obs, {w['eventos']} eventos")
        for k, e in w["modelos"].items():
            print(f"  {k:<11} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f}  "
                  + "  ".join(f"vs{r} {f(e['ic95_vs_' + r])}" for r in ("B0", "MH", "MXm_c") if "ic95_vs_" + r in e))
        print(f"  dAUC {w['dAUC']:+.3f} {[round(v, 3) for v in w['ic95_dAUC']]}")
    print(json.dumps(hyp, indent=1)); print(json.dumps(out["coeficientes_MXmc_estandarizados"], indent=1))


if __name__ == "__main__":
    main()
