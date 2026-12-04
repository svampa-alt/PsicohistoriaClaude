# EXP-017 — Baselines congelados y evaluador de los rankings 2026 y 2027

Fecha: 2026-12-04 · Estado: **baselines congelados; evaluador implementado, no ejecutado** (no hay todavía datos completos de 2026 ni de 2027).

## Por qué

Los rankings de [2026](EXP-014-ranking-2026.md) y [2027](EXP-016-ranking-2027.md) se van a comparar contra la tasa histórica (B0) y contra los golpes previos (MH). Si esas probabilidades de referencia se calcularan recién cuando lleguen los datos, la comparación podría acomodarse sin querer. Por eso se calculan y congelan **hoy**, con los mismos datos hasta 2025 y los mismos países de cada ranking.

## Baselines congelados

| Año | Archivo | B0 (igual para todos) | MH | SHA-256 |
|---|---|---|---|---|
| 2026 | [data/exp017_baselines_2026.csv](../data/exp017_baselines_2026.csv) | 3,74 % | logística sobre golpes en 2016–2025 | `dee2fc53abe867c0…` |
| 2027 | [data/exp017_baselines_2027.csv](../data/exp017_baselines_2027.csv) | 3,74 % | MH2: logística sobre golpes en t−11..t−2 (2016–2025) | `bef310ff6a284321…` |

B0 es la tasa histórica expansiva de 1960–2025, suavizada. Hashes completos en [EXP-017-baselines.json](EXP-017-baselines.json).

## Cómo evaluar cuando haya datos

```bash
python src/exp017_evaluacion_prospectiva.py evaluar 2026 ruta/al/powell_thyne_con_2026_completo.csv
```

Informa el AUC del ranking, el Brier del modelo contra B0 y MH, y el puesto de cada país con intento de golpe. Con un solo año no hay intervalos útiles: el resultado es anecdótico hasta acumular varios años.
