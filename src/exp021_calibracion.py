"""EXP-021: diagnostico de calibracion del modelo congelado de EXP-013 (issue #4).

Descriptivo: no ajusta ni elige ningun modelo nuevo. Usa src/exp013_modelo_congelado.py sin
modificarlo. Solo biblioteca estandar.
"""
import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp011_evaluate as e11  # noqa: E402
import exp013_modelo_congelado as f13  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("B0", "MH", "MXm", "MXm_c", "MXm_r5")
PERIODS = ((1990, 1999), (2000, 2009), (2010, 2019), (2020, 2025), (1990, 2025))


def oe_ratio_ci(ps, ys, years, reps=m.BOOT_REPS, seed=m.SEED):
    """Razon observados/esperados y su IC95 remuestreando anios completos."""
    acc = defaultdict(lambda: [0.0, 0.0])
    for p, y, year in zip(ps, ys, years):
        acc[year][0] += y
        acc[year][1] += p
    blocks = [acc[k] for k in sorted(acc)]
    rng = random.Random(seed)
    ratios = []
    for _ in range(reps):
        o = e = 0.0
        for _ in blocks:
            b = blocks[rng.randrange(len(blocks))]
            o, e = o + b[0], e + b[1]
        if e > 0:
            ratios.append(o / e)
    ratios.sort()
    q = lambda fr: ratios[min(len(ratios) - 1, int(round(fr * (len(ratios) - 1))))]  # noqa: E731
    total_e = sum(ps)
    return {"observados": sum(ys), "esperados": total_e,
            "o_e": sum(ys) / total_e if total_e else None, "ic95": [q(0.025), q(0.975)]}


def diagnose(test, preds, lo, hi, reps=m.BOOT_REPS):
    idx = [i for i, r in enumerate(test) if lo <= r["year"] <= hi]
    ys = [test[i]["outcome"] for i in idx]
    years = [test[i]["year"] for i in idx]
    out = {"n": len(ys), "eventos": sum(ys), "modelos": {}}
    for k in MODELS:
        p = [preds[k][i] for i in idx]
        out["modelos"][k] = {"brier": m.brier_score(p, ys), "auc": m.auc(p, ys),
                             "o_e": oe_ratio_ci(p, ys, years, reps),
                             "quintiles": m.calibration(p, ys, 5)}
    return out


def main():
    parser = argparse.ArgumentParser(description="EXP-021: calibracion del modelo congelado")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-021-results.json")
    args = parser.parse_args()
    test, preds = f13.predictions(e11.read_panel(args.panel))
    out = {"experimento": "EXP-021", "tipo": "descriptivo (sin modelos nuevos)", "modelo": "EXP-013 congelado",
           "periodos": {f"{lo}_{hi}": diagnose(test, preds, lo, hi) for lo, hi in PERIODS}}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, w in out["periodos"].items():
        print(f"\n== {name}: {w['n']} obs, {w['eventos']} eventos")
        for k, e in w["modelos"].items():
            oe = e["o_e"]
            print(f"  {k:<7} Brier {e['brier']:.5f} AUC {e['auc']:.3f} O/E {oe['o_e']:.2f} "
                  f"[{oe['ic95'][0]:.2f}, {oe['ic95'][1]:.2f}]  esperados {oe['esperados']:.1f}")
            if name in ("1990_2025", "2020_2025"):
                print("          " + " | ".join(f"Q{q['quintil']} {100*q['p_media']:.2f}%→{100*q['tasa_observada']:.2f}% ({q['eventos']})"
                                               for q in e["quintiles"]))


if __name__ == "__main__":
    main()
