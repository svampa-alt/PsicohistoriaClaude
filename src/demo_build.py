"""Genera la demo publica (docs/index.html) con el modelo actual sobre el panel V-Dem.

Modelos (entrenados en 1960-1989, evaluados en 1990-2025, mismas filas):
B0, MH, MXs_c (EXP-007), MXm_c (EXP-011, preregistrado) y MXm_r5 (EXP-013,
exploratorio). Son evaluaciones historicas, no pronosticos a futuro.
Solo biblioteca estandar.
"""
import argparse
import csv
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp007_interacciones as x  # noqa: E402
import exp011_evaluate as e11  # noqa: E402
import exp013_modelo_congelado as c13  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = "/*__DEMO_JSON__*/null"
ORDER = ("B0", "MH", "MXs_c", "MXm_c", "MXm_r5")


def build(rows, reps=m.BOOT_REPS):
    test, preds = c13.predictions(rows)
    t2, p2 = x.fit_predict(rows, specs={"MXs": x.SPECS["MXs"]})
    assert [(r["year"], r["entity"]) for r in t2] == [(r["year"], r["entity"]) for r in test]
    preds["MXs_c"] = p2["MXs_c"]
    ys = [r["outcome"] for r in test]
    years = [r["year"] for r in test]
    b0 = m.brier_score(preds["B0"], ys)
    modelos = {}
    for k in ORDER:
        bs = m.brier_score(preds[k], ys)
        ci = None if k == "B0" else m.block_bootstrap_delta(preds[k], preds["B0"], ys, years, reps)
        modelos[k] = {"brier": round(bs, 5), "auc": round(m.auc(preds[k], ys), 3), "skill": round(1 - bs / b0, 4),
                      "tipo": "exploratorio" if k == "MXm_r5" else "preespecificado",
                      "ic95": None if ci is None else [round(v, 5) for v in ci]}
    countries = defaultdict(lambda: {"years": [], "MX": [], "MT": [], "B0": [], "coup": [], "T": []})
    for i, r in enumerate(test):
        c = countries[r["entity"]]
        c["years"].append(r["year"])
        c["coup"].append(r["outcome"])
        c["T"].append(round(r["T"], 3))
        c["MX"].append(round(preds["MXm_c"][i], 4))
        c["MT"].append(round(preds["MH"][i], 4))
        c["B0"].append(round(preds["B0"][i], 4))
    history = defaultdict(list)
    for r in rows:
        if r["outcome"]:
            history[r["entity"]].append(r["year"])
    for name, c in countries.items():
        c["coup_years_panel"] = history.get(name, [])
    annual = annual_series(rows, test, preds)
    return {"actualizado": "EXP-003 a EXP-017", "anual": annual, "aviso": "Evaluacion historica; no son pronosticos a futuro.",
            "n_prueba": len(test), "eventos_prueba": sum(ys), "modelos": modelos,
            "countries": dict(sorted(countries.items()))}


def annual_series(rows, test, preds):
    """Tasa observada por anio (1960-2025) y probabilidad media predicha (1990-2025) por B0, MH y MXm_c."""
    obs = defaultdict(lambda: [0, 0])
    for r in rows:
        obs[r["year"]][0] += r["outcome"]
        obs[r["year"]][1] += 1
    pred = defaultdict(lambda: defaultdict(list))
    for i, r in enumerate(test):
        for k in ("B0", "MH", "MXm_c"):
            pred[r["year"]][k].append(preds[k][i])
    out = []
    for y in sorted(obs):
        e = {"anio": y, "tasa": round(obs[y][0] / obs[y][1], 4), "n": obs[y][1]}
        for k, v in pred.get(y, {}).items():
            e[k] = round(sum(v) / len(v), 4)
        out.append(e)
    return out


RANKINGS = (("2026", "EXP-014", "data/exp014_ranking_2026.csv", "research/EXP-014-ranking-2026.json"),
            ("2027", "EXP-016", "data/exp016_ranking_2027.csv", "research/EXP-016-ranking-2027.json"))


def load_rankings(root=ROOT, top=15):
    """Rankings congelados (juego estadistico): se leen tal cual fueron publicados."""
    out = []
    for year, exp, path, meta in RANKINGS:
        if not (root / path).exists():
            continue
        with open(root / path, encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        info = json.loads((root / meta).read_text(encoding="utf-8"))
        out.append({"anio": year, "exp": exp, "fecha": info.get("fecha"), "n": len(rows),
                    "hash": info.get("sha256_ranking_csv", "")[:16],
                    "top": [{"puesto": int(r["puesto"]), "pais": r["pais"]} for r in rows[:top]]})
    return out


def load_spanish_names(keys, path=ROOT / "data" / "nombres_paises_es.json"):
    """Nombres en espanol para mostrar (los datos siguen usando el nombre de la fuente)."""
    if not path.exists():
        return {}
    names = json.loads(path.read_text(encoding="utf-8"))
    return {k: names[k] for k in sorted(keys) if k in names and names[k] != k}


def render(template, demo):
    if PLACEHOLDER not in template:
        raise ValueError("La plantilla no contiene " + PLACEHOLDER)
    payload = json.dumps(demo, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return template.replace(PLACEHOLDER, payload.replace("</", "<\\/"))


def main():
    parser = argparse.ArgumentParser(description="Demo publica actualizada")
    parser.add_argument("--panel", type=Path, default=ROOT / "data" / "exp011_panel.csv")
    parser.add_argument("--template", type=Path, default=ROOT / "docs" / "_plantilla_v2.html")
    parser.add_argument("--json", type=Path, default=ROOT / "docs" / "demo.json")
    parser.add_argument("--page", type=Path, default=ROOT / "docs" / "index.html")
    args = parser.parse_args()
    demo = build(e11.read_panel(args.panel))
    demo["rankings"] = load_rankings()
    demo["nombres_es"] = load_spanish_names(set(demo["countries"]) | {x["pais"] for r in demo["rankings"] for x in r["top"]})
    args.json.write_text(json.dumps(demo, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    args.page.write_text(render(args.template.read_text(encoding="utf-8"), demo), encoding="utf-8")
    print(json.dumps(demo["modelos"], indent=1), demo["n_prueba"], demo["eventos_prueba"], len(demo["countries"]))


if __name__ == "__main__":
    main()
