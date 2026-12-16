"""EXP-019: inicio de conflicto armado interno (UCDP Onset 25.1) como familia de eventos.

Preregistro: research/EXP-019-preregistro.md. Solo biblioteca estandar.
"""
import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp007_interacciones as x  # noqa: E402
import exp011_evaluate as e11  # noqa: E402
import exp012_evaluate as e12  # noqa: E402
import exp018_conflicto as c18  # noqa: E402
from psicohistoria import evaluate_baseline  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
YEAR_MAX = 2024
SPECS = {"MHo": ("conf_prev10",), "MO": e11.SPECS["MXm"] + ("conf_prev10",)}


def onset_years(rows, column="onset2"):
    """Filas de UCDP Onset -> set de (cow, anio) con inicio."""
    out = set()
    for r in rows:
        if str(r.get(column, "")).strip() == "1":
            for cow in c18.parse_codes(r["gwno_a"]):
                out.add((cow, int(r["year"])))
    return out


def build(rows, cow_of, onsets, active):
    out = []
    for r in rows:
        if r["year"] > YEAR_MAX:
            continue
        cow = cow_of[(r["entity"], r["year"])]
        out.append({**r, "coup_outcome": r["outcome"], "outcome": int((cow, r["year"]) in onsets),
                    "conf_prev10": float(sum((cow, y) in active for y in range(r["year"] - 10, r["year"])))})
    return out


def evaluate(rows, reps=m.BOOT_REPS):
    test, preds = x.fit_predict(rows, specs=SPECS)
    b0 = {(p["year"], p["entity"]): p["p"] for p in evaluate_baseline(rows, m.TEST_START)["predictions"]}
    preds["B0"] = [b0[(r["year"], r["entity"])] for r in test]
    ys = [r["outcome"] for r in test]
    years = [r["year"] for r in test]
    models = {}
    for k in ("B0", "MHo", "MHo_c", "MO", "MO_c"):
        e = {"brier": m.brier_score(preds[k], ys), "auc": m.auc(preds[k], ys), "p_media": sum(preds[k]) / len(ys)}
        for ref in ("B0", "MHo"):
            if ref != k:
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(preds[k], preds[ref], ys, years, reps)
        models[k] = e
    episodes = []
    for i, r in enumerate(test):
        if r["outcome"]:
            pos, n = e12.rank_in_year(test, preds["MO_c"], i)
            episodes.append({"anio": r["year"], "pais": r["entity"], "puesto": pos, "de": n, "p": preds["MO_c"][i]})
    return test, models, episodes


def main():
    parser = argparse.ArgumentParser(description="EXP-019: inicio de conflicto interno")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--onset", type=Path, default=ROOT / "_fuentes" / "ucdp" / "ucdp-intrastate-country-onset-251.csv")
    parser.add_argument("--acd", type=Path, default=ROOT / "_fuentes" / "ucdp" / "ucdp-prio-acd-261-csv.zip")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-019-results.json")
    args = parser.parse_args()
    base = e11.read_panel(args.panel)
    with open(args.panel, encoding="utf-8", newline="") as f:
        cow_of = {(r["country"], int(r["year"])): int(r["cow"]) for r in csv.DictReader(f)}
    with open(args.onset, encoding="utf-8", newline="") as f:
        onsets = onset_years(list(csv.DictReader(f)))
    active, _ = c18.conflict_years(c18.read_acd(args.acd))
    rows = build(base, cow_of, onsets, active)
    test, models, episodes = evaluate(rows)
    mo = models["MO_c"]
    hyp = {"O1_mejor_que_B0": {"ic95": mo["ic95_vs_B0"], "cumplida": mo["ic95_vs_B0"][1] < 0},
           "O2_mejor_que_MHo": {"ic95": mo["ic95_vs_MHo"], "cumplida": mo["ic95_vs_MHo"][1] < 0},
           "O3_auc_ge_070": {"auc": mo["auc"], "cumplida": mo["auc"] >= 0.70}}
    train = [r for r in rows if r["year"] < m.TEST_START]
    model = m.fit_logistic([[r[f] for f in SPECS["MO"]] for r in train], [r["outcome"] for r in train], m.RIDGE)
    out = {"experimento": "EXP-019", "preregistro": "research/EXP-019-preregistro.md",
           "fuentes": {"onset": "UCDP Onset 25.1 (onset2)", "acd": "UCDP/PRIO ACD 26.1"},
           "filas": len(rows), "eventos": sum(r["outcome"] for r in rows),
           "eventos_entrenamiento": sum(r["outcome"] for r in train),
           "n_prueba": len(test), "eventos_prueba": sum(r["outcome"] for r in test),
           "coeficientes_MO_estandarizados": dict(zip(("intercepto",) + SPECS["MO"], model["beta"])),
           "modelos": models, "hipotesis": hyp, "episodios_prueba": episodes}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"filas {out['filas']} eventos {out['eventos']} (entren. {out['eventos_entrenamiento']}, prueba {out['eventos_prueba']} de {out['n_prueba']})")
    for k, e in models.items():
        print(f"  {k:<6} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f}  "
              + "  ".join(f"vs{r} [{e['ic95_vs_' + r][0]:+.5f}, {e['ic95_vs_' + r][1]:+.5f}]" for r in ("B0", "MHo") if "ic95_vs_" + r in e))
    print(json.dumps(hyp, indent=1)); print(json.dumps(out["coeficientes_MO_estandarizados"], indent=1))
    top = sorted(episodes, key=lambda e: e["puesto"])
    print("mejor anticipados:", [(e["anio"], e["pais"], e["puesto"]) for e in top[:10]])
    print("peor anticipados:", [(e["anio"], e["pais"], e["puesto"]) for e in top[-8:]])


if __name__ == "__main__":
    main()
