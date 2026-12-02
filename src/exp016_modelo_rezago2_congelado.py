"""EXP-016: especificacion congelada MXm2_r5 (rezago de dos anios).

Congelado el 2026-12-02 tras EXP-015 (L1 y L2 cumplidas). NO MODIFICAR: el
SHA-256 de este archivo queda registrado en research/EXP-016-ranking-2027.md;
cualquier cambio invalida la prueba prospectiva. Solo biblioteca estandar.

Para el anio objetivo t: explicativas de t-2 (E, P, I, log PIB, golpes en
t-11..t-2, poder militar, movilizacion); logistica con ridge 1 entrenada con
todas las filas de rezago 2 disponibles; nivel recalibrado con los errores del
modelo en los anios t-6..t-2.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import exp003_model as m  # noqa: E402
import exp009_recalibracion as r9  # noqa: E402

FEATURES = ("E", "P", "I", "loggdp_lag", "coups_prev10", "mil_lag", "mob_lag")
RIDGE = 1.0
WINDOW = 5


def fit(rows2):
    return m.fit_logistic([[r[f] for f in FEATURES] for r in rows2], [r["outcome"] for r in rows2], RIDGE)


def forecast(rows2, target_year, features_t2):
    """rows2: filas historicas de rezago 2 (explicativas de t-2, outcome de t), todas con anio < target_year.
    features_t2: filas con las explicativas del anio target_year-2. Devuelve (probabilidades, desplazamiento)."""
    if any(r["year"] >= target_year for r in rows2):
        raise ValueError("Las filas historicas deben ser anteriores al anio objetivo")
    model = fit(rows2)
    z = lambda r: r9.logit(m.predict_logistic(model, [r[f] for f in FEATURES]))  # noqa: E731
    past = [r for r in rows2 if target_year - WINDOW - 1 <= r["year"] <= target_year - 2]
    offset = r9.fit_offset([z(r) for r in past], [r["outcome"] for r in past])
    return [m._sigmoid(z(r) + offset) for r in features_t2], offset
