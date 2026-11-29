"""EXP-013: especificacion congelada MXm_r5 (research/EXP-013-modelo-congelado.md).

No genera pronosticos. Calcula el desempeno historico (exploratorio) con
entrenamiento 1960-1989 y prueba 1990-2025. Solo biblioteca estandar.
"""
import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp004_tendencia as t  # noqa: E402
import exp009_recalibracion as r9  # noqa: E402
import exp011_evaluate as e11  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FEATURES = ("E", "P", "I", "loggdp_lag", "coups_prev10", "mil_lag", "mob_lag")
WINDOW = 5


def fit(train):
    return m.fit_logistic([[r[f] for f in FEATURES] for r in train], [r["outcome"] for r in train], m.RIDGE)


def predictions(rows, test_start=m.TEST_START, window=WINDOW):
    """MXm crudo, MXm_c (correccion k=10) y MXm_r5 (recalibracion con errores de t-5..t-1)."""
    rows = sorted(rows, key=lambda r: (r["year"], r["entity"]))
    train = [r for r in rows if r["year"] < test_start]
    model = fit(train)
    raw = {(r["year"], r["entity"]): m.predict_logistic(model, [r[f] for f in FEATURES]) for r in rows}
    by_year = defaultdict(list)
    for r in rows:
        by_year[r["year"]].append(r)
    test = [r for r in rows if r["year"] >= test_start]
    r_0 = t.smoothed_rate(sum(r["outcome"] for r in train), len(train))
    rate10 = t.recent_rates(rows, 10)
    offsets = {}
    for year in sorted({r["year"] for r in test}):
        past = [r for y in range(year - window, year) for r in by_year.get(y, [])]
        offsets[year] = r9.fit_offset([r9.logit(raw[(r["year"], r["entity"])]) for r in past],
                                      [r["outcome"] for r in past])
    p = [raw[(r["year"], r["entity"])] for r in test]
    base = m.run_models(rows, test_start=test_start, exploratory=False)["predictions"]
    return test, {"B0": base["B0"], "MH": base["MH"], "MXm": p,
                  "MXm_c": [t.shift(q, rate10[r["year"]], r_0) for q, r in zip(p, test)],
                  "MXm_r5": [m._sigmoid(r9.logit(q) + offsets[r["year"]]) for q, r in zip(p, test)]}


def summarize(test, preds, lo, hi, reps=m.BOOT_REPS):
    idx = [i for i, r in enumerate(test) if lo <= r["year"] <= hi]
    ys = [test[i]["outcome"] for i in idx]
    years = [test[i]["year"] for i in idx]
    p = {k: [v[i] for i in idx] for k, v in preds.items()}
    out = {"n": len(ys), "eventos": sum(ys), "tasa": sum(ys) / len(ys), "modelos": {}}
    for k, v in p.items():
        e = {"brier": m.brier_score(v, ys), "auc": m.auc(v, ys), "p_media": sum(v) / len(v)}
        for ref in ("B0", "MH", "MXm_c"):
            if ref != k:
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(v, p[ref], ys, years, reps)
        out["modelos"][k] = e
    return out


def main():
    parser = argparse.ArgumentParser(description="EXP-013: modelo congelado (sin pronosticos)")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-013-results.json")
    args = parser.parse_args()
    rows = e11.read_panel(args.panel)
    test, preds = predictions(rows)
    out = {"experimento": "EXP-013", "tipo": "exploratorio (combinacion elegida despues de ver resultados)",
           "especificacion": {"variables": list(FEATURES), "ridge": m.RIDGE, "recalibracion_ventana": WINDOW},
           "pronosticos": "ninguno (decision del usuario del 2026-11-12)",
           "1990_2025": summarize(test, preds, 1990, 2025), "2020_2025": summarize(test, preds, 2020, 2025)}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f = lambda ci: f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"  # noqa: E731
    for name in ("1990_2025", "2020_2025"):
        w = out[name]
        print(f"\n== {name}: {w['n']} obs, {w['eventos']} eventos, tasa {w['tasa']:.4f}")
        for k, e in w["modelos"].items():
            ics = "  ".join(f"vs{r} {f(e['ic95_vs_' + r])}" for r in ("B0", "MH", "MXm_c") if "ic95_vs_" + r in e)
            print(f"  {k:<7} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f}  {ics}")


if __name__ == "__main__":
    main()
