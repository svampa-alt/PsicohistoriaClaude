"""EXP-022: inflacion (Banco Mundial, FP.CPI.TOTL.ZG) como predictor de golpes
(research/EXP-022-preregistro.md).

El modelo usa solo biblioteca estandar; la traduccion de codigos de pais usa countrycode
(requirements-data.txt), igual que EXP-010. No se publica la inflacion pais por pais.
"""
import argparse
import csv
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp007_interacciones as x  # noqa: E402
import exp011_evaluate as e11  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BASE = e11.SPECS["MXm"]
SPECS = {"MXm": BASE, "MXmi": BASE + ("infl_lag", "infl_na_lag")}
EXPLORATORY = {"MXm_alta": BASE + ("infl_alta_lag", "infl_na_lag")}
REPORT = ("B0", "MH", "MXm_c", "MXmi_c", "MXm_alta_c")
HIGH = 20.0


def slog(v):
    return math.copysign(math.log1p(abs(v)), v)


def median(values):
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def add_inflation(rows, iso_of, infl, test_start=m.TEST_START):
    """Agrega infl_lag, infl_na_lag e infl_alta_lag (t-1). Imputa con la mediana del entrenamiento."""
    raw = {}
    for r in rows:
        raw[id(r)] = infl.get((iso_of.get(r["ccode"]), r["year"] - 1))
    med = median([slog(v) for r in rows if r["year"] < test_start for v in [raw[id(r)]] if v is not None])
    for r in rows:
        v = raw[id(r)]
        r["infl_na_lag"] = float(v is None)
        r["infl_lag"] = med if v is None else slog(v)
        r["infl_alta_lag"] = float(v is not None and v > HIGH)
    return med


def load_wb(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8"))[1]
    return {(r["countryiso3code"], int(r["date"])): float(r["value"]) for r in rows
            if r["value"] is not None and r["countryiso3code"]}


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
             "tipo": "exploratorio" if k == "MXm_alta_c" else "preespecificado"}
        for ref in ("B0", "MH", "MXm_c"):
            if ref != k:
                e[f"ic95_vs_{ref}"] = m.block_bootstrap_delta(p[k], p[ref], ys, years, reps)
        out["modelos"][k] = e
    out["dAUC"] = m.auc(p["MXmi_c"], ys) - m.auc(p["MXm_c"], ys)
    out["ic95_dAUC"] = x.block_bootstrap_auc_delta(p["MXmi_c"], p["MXm_c"], ys, years, reps)
    return out


def hypotheses(full):
    c = full["modelos"]["MXmi_c"]
    return {"I1_brier": {"delta": c["brier"] - full["modelos"]["MXm_c"]["brier"], "ic95": c["ic95_vs_MXm_c"],
                         "cumplida": c["ic95_vs_MXm_c"][1] < 0},
            "I2_auc": {"delta": full["dAUC"], "ic95": full["ic95_dAUC"], "cumplida": full["ic95_dAUC"][0] > 0},
            "I3_vs_B0_y_MH": {"ic95_vs_B0": c["ic95_vs_B0"], "ic95_vs_MH": c["ic95_vs_MH"],
                              "cumplida": c["ic95_vs_B0"][1] < 0 and c["ic95_vs_MH"][1] < 0}}


def main():
    import exp005_build_panel as p5
    import exp010_build_panel as e10
    parser = argparse.ArgumentParser(description="EXP-022: inflacion")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--wb", type=Path, default=ROOT / "_fuentes" / "worldbank" / "FP.CPI.TOTL.ZG.json")
    parser.add_argument("--results", type=Path, default=ROOT / "research" / "EXP-022-results.json")
    args = parser.parse_args()
    rows = e11.read_panel(args.panel)
    with open(args.panel, encoding="utf-8", newline="") as f:
        code_of = {(r["country"], int(r["year"])): int(r["ccode"]) for r in csv.DictReader(f)}
    for r in rows:
        r["ccode"] = code_of[(r["entity"], r["year"])]
    iso_of = e10.polity_iso({r["ccode"] for r in rows})
    med = add_inflation(rows, iso_of, load_wb(args.wb))
    train = [r for r in rows if r["year"] < m.TEST_START]
    model = m.fit_logistic([[r[f] for f in SPECS["MXmi"]] for r in train], [r["outcome"] for r in train], m.RIDGE)
    full, recent = evaluate(rows, 1990, 2025), evaluate(rows, 2020, 2025)
    obs = [r for r in rows if not r["infl_na_lag"]]
    explo_obs = evaluate(obs, 1990, 2025)
    na = lambda rs: {"filas": len(rs), "golpes": sum(r["outcome"] for r in rs)}  # noqa: E731
    sample = {"total": na(rows), "con_dato": na(obs), "sin_dato": na([r for r in rows if r["infl_na_lag"]]),
              "sin_dato_entrenamiento": na([r for r in train if r["infl_na_lag"]]),
              "inflacion_alta_t1": na([r for r in rows if r["infl_alta_lag"]]),
              "mediana_entrenamiento_slog": med}
    out = {"experimento": "EXP-022", "preregistro": "research/EXP-022-preregistro.md",
           "fuente": {"indicador": "FP.CPI.TOTL.ZG", "sha256": p5.sha256(args.wb),
                      "url": "https://api.worldbank.org/v2/country/all/indicator/FP.CPI.TOTL.ZG?format=json&date=1958:2025&per_page=20000",
                      "nota": "sin publicar valores por pais; licencia no verificada"},
           "muestra": sample,
           "coeficientes_MXmi_estandarizados": dict(zip(("intercepto",) + SPECS["MXmi"], model["beta"])),
           "hipotesis": hypotheses(full), "1990_2025": full, "2020_2025": recent,
           "exploratorio_solo_con_dato_1990_2025": explo_obs}
    args.results.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    f = lambda ci: f"[{ci[0]:+.5f}, {ci[1]:+.5f}]"  # noqa: E731
    print(json.dumps(sample, indent=1))
    for name, w in (("1990-2025", full), ("2020-2025", recent), ("explo con dato", explo_obs)):
        print(f"\n== {name}: {w['n']} obs, {w['eventos']} eventos")
        for k, e in w["modelos"].items():
            print(f"  {k:<11} Brier {e['brier']:.5f} AUC {e['auc']:.3f} p̄ {e['p_media']:.4f}  "
                  + "  ".join(f"vs{r} {f(e['ic95_vs_' + r])}" for r in ("B0", "MH", "MXm_c") if "ic95_vs_" + r in e))
        print(f"  dAUC {w['dAUC']:+.3f} {[round(v, 3) for v in w['ic95_dAUC']]}")
    print(json.dumps(out["hipotesis"], indent=1)); print(json.dumps(out["coeficientes_MXmi_estandarizados"], indent=1))


if __name__ == "__main__":
    main()
