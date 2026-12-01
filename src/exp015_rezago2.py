"""EXP-015: modelo con rezago de dos anios (preregistro: research/EXP-015-preregistro.md).

El panel de rezago 2 se arma desde data/exp011_panel.csv: para la fila (pais, t)
se toman las explicativas de la fila (pais, t-1), que ya son datos de t-2
(y golpes previos de t-11..t-2), y el resultado de la fila (pais, t).
Solo biblioteca estandar.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp009_recalibracion as r9  # noqa: E402
import exp011_evaluate as e11  # noqa: E402
import exp013_modelo_congelado as c13  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FEATURES = c13.FEATURES
WINDOW = 5  # anios t-6..t-2


def lag2_rows(rows):
    """Filas con explicativas de t-2: copia las de (pais, t-1) y el outcome de (pais, t)."""
    by = {(r["entity"], r["year"]): r for r in rows}
    out = []
    for r in rows:
        prev = by.get((r["entity"], r["year"] - 1))
        if prev is None:
            continue
        out.append({"entity": r["entity"], "year": r["year"], "outcome": r["outcome"],
                    **{f: prev[f] for f in FEATURES}})
    return sorted(out, key=lambda r: (r["year"], r["entity"]))


def predict(rows2, test_start=m.TEST_START, window=WINDOW):
    """MXm2 crudo, MXm2_r5 (recalibracion con errores de t-6..t-2) y MH2, mas B0."""
    train = [r for r in rows2 if r["year"] < test_start]
    model = c13.fit(train)
    mh2 = m.fit_logistic([[r["coups_prev10"]] for r in train], [r["outcome"] for r in train], m.RIDGE)
    raw = {(r["year"], r["entity"]): m.predict_logistic(model, [r[f] for f in FEATURES]) for r in rows2}
    by_year = defaultdict(list)
    for r in rows2:
        by_year[r["year"]].append(r)
    test = [r for r in rows2 if r["year"] >= test_start]
    offsets = {}
    for year in sorted({r["year"] for r in test}):
        past = [r for y in range(year - window - 1, year - 1) for r in by_year.get(y, [])]
        offsets[year] = r9.fit_offset([r9.logit(raw[(r["year"], r["entity"])]) for r in past],
                                      [r["outcome"] for r in past])
    b0 = {(p["year"], p["entity"]): p["p"] for p in
          m.evaluate_baseline(rows2, test_start)["predictions"]}
    return test, {"B0": [b0[(r["year"], r["entity"])] for r in test],
                  "MH2": [m.predict_logistic(mh2, [r["coups_prev10"]]) for r in test],
                  "MXm2": [raw[(r["year"], r["entity"])] for r in test],
                  "MXm2_r5": [m._sigmoid(r9.logit(raw[(r["year"], r["entity"])]) + offsets[r["year"]]) for r in test]}


def evaluate(rows, reps=m.BOOT_REPS):
    rows2 = lag2_rows(rows)
    test, preds = predict(rows2)
    keys = {(r["year"], r["entity"]) for r in test}
    t1, p1 = c13.predictions(rows)
    idx1 = {(r["year"], r["entity"]): i for i, r in enumerate(t1)}
    preds["MH"] = [p1["MH"][idx1[(r["year"], r["entity"])]] for r in test]
    preds["MXm_r5_rezago1"] = [p1["MXm_r5"][idx1[(r["year"], r["entity"])]] for r in test]
    assert keys <= set(idx1)
    ys = [r["outcome"] for r in test]
    years = [r["year"] for r in test]
    out = {"n": len(ys), "eventos": sum(ys), "modelos": {}}
    for k, v in preds.items():
        e = {"brier": m.brier_score(v, ys), "auc": m.auc(v, ys), "p_media": sum(v) / len(v)}
        for ref in ("B0", "MH2", "MH", "MXm_r5_rezago1"):
            if ref != k:
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(v, preds[ref], ys, years, reps)
        out["modelos"][k] = e
    return out


def main():
    parser = argparse.ArgumentParser(description="EXP-015: rezago de dos anios")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-015-results.json")
    args = parser.parse_args()
    out = evaluate(e11.read_panel(args.panel))
    mx = out["modelos"]["MXm2_r5"]
    hyp = {"L1_mejor_que_B0": {"ic95": mx["ic95_vs_B0"], "cumplida": mx["ic95_vs_B0"][1] < 0},
           "L2_mejor_que_MH2": {"ic95": mx["ic95_vs_MH2"], "cumplida": mx["ic95_vs_MH2"][1] < 0},
           "L3_vs_rezago1": {"delta_brier": mx["brier"] - out["modelos"]["MXm_r5_rezago1"]["brier"],
                             "ic95": mx["ic95_vs_MXm_r5_rezago1"],
                             "delta_auc": mx["auc"] - out["modelos"]["MXm_r5_rezago1"]["auc"]}}
    hyp["publicar_ranking_2027"] = hyp["L1_mejor_que_B0"]["cumplida"] and hyp["L2_mejor_que_MH2"]["cumplida"]
    res = {"experimento": "EXP-015", "preregistro": "research/EXP-015-preregistro.md",
           "panel_base": "data/exp011_panel.csv", "prueba": "1990-2025", "hipotesis": hyp, **out}
    args.results.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f = lambda ci: f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"  # noqa: E731
    print(f"{out['n']} obs, {out['eventos']} eventos")
    for k, e in out["modelos"].items():
        print(f"  {k:<15} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f}  "
              + "  ".join(f"vs{r} {f(e['ic95_vs_' + r])}" for r in ("B0", "MH2") if "ic95_vs_" + r in e))
    print(json.dumps(hyp, indent=1))


if __name__ == "__main__":
    main()
