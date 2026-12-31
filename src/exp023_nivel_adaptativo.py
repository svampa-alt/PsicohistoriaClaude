"""EXP-023: nivel adaptativo con memoria corta ponderada (preregistro: research/EXP-023-preregistro.md).

MXm (variables de EXP-013, que no se modifica) entrenado en 1960-1989. Para cada anio t se ajusta
un desplazamiento del intercepto con los errores del modelo en t-k..t-1:
  MXm_ew: k=10, peso 0.5**((t-1-y)/2) (vida media de 2 anios)  -- primario
  MXm_r3: k=3, pesos iguales                                    -- secundario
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
import exp013_modelo_congelado as f13  # noqa: E402
import exp021_calibracion as c21  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
EW_WINDOW, EW_HALF_LIFE, R3_WINDOW = 10, 2.0, 3
MARGIN_A2 = 0.0002
MODELS = ("B0", "MH", "MXm", "MXm_c", "MXm_r5", "MXm_ew", "MXm_r3")
PERIODS = ((1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025), (1990, 2025))


def fit_weighted_offset(logits, ys, weights, ridge=r9.RIDGE_A, iters=200):
    """Desplazamiento a que maximiza sum w·loglik(sigma(z + a)) - ridge/2·a² (Newton amortiguado)."""
    a = 0.0
    for _ in range(iters):
        ps = [m._sigmoid(z + a) for z in logits]
        grad = sum(w * (p - y) for p, y, w in zip(ps, ys, weights)) + ridge * a
        hess = sum(w * p * (1 - p) for p, w in zip(ps, weights)) + ridge
        step = max(-1.0, min(1.0, grad / hess))
        a -= step
        if abs(step) < 1e-12:
            break
    return a


def year_weight(year, target, half_life=EW_HALF_LIFE):
    return 0.5 ** ((target - 1 - year) / half_life)


def offsets_by_year(test_years, by_year, raw, window, half_life=None):
    """Desplazamiento para cada anio t usando solo filas de t-window..t-1."""
    out = {}
    for year in test_years:
        past = [r for y in range(year - window, year) for r in by_year.get(y, [])]
        w = [year_weight(r["year"], year, half_life) if half_life else 1.0 for r in past]
        out[year] = fit_weighted_offset([r9.logit(raw[(r["year"], r["entity"])]) for r in past],
                                        [r["outcome"] for r in past], w)
    return out


def predictions(rows, test_start=m.TEST_START):
    test, preds = f13.predictions(rows, test_start=test_start)
    srt = sorted(rows, key=lambda r: (r["year"], r["entity"]))
    train = [r for r in srt if r["year"] < test_start]
    model = f13.fit(train)
    raw = {(r["year"], r["entity"]): m.predict_logistic(model, [r[f] for f in f13.FEATURES]) for r in srt}
    by_year = defaultdict(list)
    for r in srt:
        by_year[r["year"]].append(r)
    years = sorted({r["year"] for r in test})
    off_ew = offsets_by_year(years, by_year, raw, EW_WINDOW, EW_HALF_LIFE)
    off_r3 = offsets_by_year(years, by_year, raw, R3_WINDOW)
    p = [raw[(r["year"], r["entity"])] for r in test]
    assert all(abs(a - b) < 1e-12 for a, b in zip(p, preds["MXm"])), "MXm debe coincidir con EXP-013"
    preds["MXm_ew"] = [m._sigmoid(r9.logit(q) + off_ew[r["year"]]) for q, r in zip(p, test)]
    preds["MXm_r3"] = [m._sigmoid(r9.logit(q) + off_r3[r["year"]]) for q, r in zip(p, test)]
    return test, preds, {"MXm_ew": off_ew, "MXm_r3": off_r3}


def annual_gap(test, ps, lo, hi):
    acc = defaultdict(lambda: [0, 0, 0.0])
    for r, p in zip(test, ps):
        if lo <= r["year"] <= hi:
            a = acc[r["year"]]
            a[0], a[1], a[2] = a[0] + 1, a[1] + r["outcome"], a[2] + p
    return sum(abs(a[2] / a[0] - a[1] / a[0]) for a in acc.values()) / len(acc)


def evaluate(test, preds, lo, hi, reps=m.BOOT_REPS):
    idx = [i for i, r in enumerate(test) if lo <= r["year"] <= hi]
    ys = [test[i]["outcome"] for i in idx]
    years = [test[i]["year"] for i in idx]
    p = {k: [preds[k][i] for i in idx] for k in MODELS}
    out = {"n": len(ys), "eventos": sum(ys), "tasa": sum(ys) / len(ys), "modelos": {}}
    for k in MODELS:
        e = {"brier": m.brier_score(p[k], ys), "auc": m.auc(p[k], ys), "p_media": sum(p[k]) / len(p[k]),
             "brecha_media_anual": annual_gap([test[i] for i in idx], p[k], lo, hi),
             "o_e": c21.oe_ratio_ci(p[k], ys, years, reps), "quintiles": m.calibration(p[k], ys, 5)}
        for ref in ("B0", "MH", "MXm_r5"):
            if ref != k:
                e[f"delta_vs_{ref}"] = e["brier"] - m.brier_score(p[ref], ys)
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(p[k], p[ref], ys, years, reps)
        out["modelos"][k] = e
    return out


def hypotheses(full, recent):
    ew, r5 = full["modelos"]["MXm_ew"], full["modelos"]["MXm_r5"]
    g_ew, g_r5 = recent["modelos"]["MXm_ew"]["brecha_media_anual"], recent["modelos"]["MXm_r5"]["brecha_media_anual"]
    return {
        "A1_brecha_2020_2025": {"MXm_ew": g_ew, "MXm_r5": g_r5, "cumplida": g_ew < g_r5},
        "A2_no_inferior_1990_2025": {"delta": ew["delta_vs_MXm_r5"], "ic95": ew["ic95_vs_MXm_r5"],
                                     "margen": MARGIN_A2, "cumplida": ew["ic95_vs_MXm_r5"][1] < MARGIN_A2},
        "A3_vs_B0_y_MH": {"ic95_vs_B0": ew["ic95_vs_B0"], "ic95_vs_MH": ew["ic95_vs_MH"],
                          "cumplida": ew["ic95_vs_B0"][1] < 0 and ew["ic95_vs_MH"][1] < 0}}


def per_year(test, preds, offsets, lo=2016, hi=2025):
    acc = {}
    for i, r in enumerate(test):
        if lo <= r["year"] <= hi:
            d = acc.setdefault(r["year"], {"n": 0, "eventos": 0, **{k: 0.0 for k in ("MXm", "MXm_r5", "MXm_ew", "MXm_r3")}})
            d["n"] += 1
            d["eventos"] += r["outcome"]
            for k in ("MXm", "MXm_r5", "MXm_ew", "MXm_r3"):
                d[k] += preds[k][i]
    return {y: {"tasa": d["eventos"] / d["n"], "eventos": d["eventos"],
                **{f"p_{k}": d[k] / d["n"] for k in ("MXm", "MXm_r5", "MXm_ew", "MXm_r3")},
                "offset_ew": offsets["MXm_ew"][y], "offset_r3": offsets["MXm_r3"][y]}
            for y, d in sorted(acc.items())}


def main():
    parser = argparse.ArgumentParser(description="EXP-023: nivel adaptativo con memoria ponderada")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-023-results.json")
    args = parser.parse_args()
    test, preds, offsets = predictions(e11.read_panel(args.panel))
    periods = {f"{lo}_{hi}": evaluate(test, preds, lo, hi) for lo, hi in PERIODS}
    hyp = hypotheses(periods["1990_2025"], periods["2020_2025"])
    out = {"experimento": "EXP-023", "preregistro": "research/EXP-023-preregistro.md", "panel": "data/exp011_panel.csv",
           "especificacion": {"MXm_ew": {"ventana": EW_WINDOW, "vida_media": EW_HALF_LIFE}, "MXm_r3": {"ventana": R3_WINDOW}},
           "hipotesis": hyp, "periodos": periods, "por_anio": per_year(test, preds, offsets)}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f = lambda ci: f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"  # noqa: E731
    for name, w in periods.items():
        print(f"\n== {name}: {w['n']} obs, {w['eventos']} eventos, tasa {w['tasa']:.4f}")
        for k, e in w["modelos"].items():
            oe = e["o_e"]
            ics = "  ".join(f"vs{r} {f(e['ic95_vs_' + r])}" for r in ("B0", "MH", "MXm_r5") if "ic95_vs_" + r in e)
            print(f"  {k:<7} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f} "
                  f"O/E {oe['o_e']:.2f} [{oe['ic95'][0]:.2f}, {oe['ic95'][1]:.2f}] brecha {e['brecha_media_anual']:.4f}  {ics}")
    print("\n", json.dumps(hyp, indent=1))
    for y, d in out["por_anio"].items():
        print(y, f"tasa {d['tasa']:.4f} ({d['eventos']})  MXm {d['p_MXm']:.4f} r5 {d['p_MXm_r5']:.4f} "
                 f"ew {d['p_MXm_ew']:.4f} r3 {d['p_MXm_r3']:.4f}  a_ew {d['offset_ew']:+.2f}")


if __name__ == "__main__":
    main()
