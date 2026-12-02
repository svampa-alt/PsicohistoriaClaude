"""EXP-016: ranking de riesgo de golpe para 2027 con el modelo congelado de rezago 2.

Juego estadistico, no prediccion. Datos hasta 2025. Verifica el hash del modelo congelado.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp006_build_panel as p6  # noqa: E402
import exp011_evaluate as e11  # noqa: E402
import exp014_ranking_2026 as r14  # noqa: E402
import exp015_rezago2 as x15  # noqa: E402
import exp016_modelo_rezago2_congelado as fz  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FROZEN_FILE = ROOT / "src" / "exp016_modelo_rezago2_congelado.py"
TARGET = 2027


def main(frozen_prefix):
    frozen = hashlib.sha256(FROZEN_FILE.read_bytes()).hexdigest()
    if not frozen.startswith(frozen_prefix):
        raise SystemExit(f"El modelo congelado cambio ({frozen})")
    rows = e11.read_panel(ROOT / "data" / "exp011_panel.csv")
    rows2 = x15.lag2_rows(rows)                      # historico: outcomes 1961-2025
    feats, _, _ = r14.build_target_rows(ROOT / "_fuentes" / "worldbank" / "NY.GDP.PCAP.KD_2020_2025.json")
    with open(ROOT / "data" / "exp011_manifest.json", encoding="utf-8") as f:
        q = json.load(f)["cuantiles_v2cagenmob_entrenamiento"]
    for r in feats:                                  # filas 2026 = explicativas de 2025 (t-2 para 2027)
        r["mob_lag"] = p6.clip((r["mob_raw_lag"] - q["q05"]) / (q["q95"] - q["q05"]))
    ps, offset = fz.forecast(rows2, TARGET, feats)
    ranking = r14.rank([(r["country"], p) for r, p in zip(feats, ps)])
    out_csv = ROOT / "data" / "exp016_ranking_2027.csv"
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["puesto", "pais", "p_relativa"])
        for e in ranking:
            w.writerow([e["puesto"], e["pais"], format(e["p"], ".6f")])
    info = {"experimento": "EXP-016", "fecha": "2026-12-02", "anio_objetivo": TARGET,
            "naturaleza": "juego estadistico: ranking de riesgo relativo, no prediccion",
            "sha256_modelo_congelado": frozen,
            "sha256_ranking_csv": hashlib.sha256(out_csv.read_bytes()).hexdigest(),
            "filas_entrenamiento": len(rows2), "desplazamiento_recalibracion": offset,
            "paises_rankeados": len(ranking), "p_media": sum(ps) / len(ps)}
    (ROOT / "research" / "EXP-016-ranking-2027.json").write_text(json.dumps(info, ensure_ascii=False, indent=2) + "\n",
                                                                 encoding="utf-8")
    print(json.dumps(info, ensure_ascii=False, indent=1))
    for e in ranking[:15]:
        print(e["puesto"], e["pais"], round(e["p"], 4))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "606647317afa505c")
