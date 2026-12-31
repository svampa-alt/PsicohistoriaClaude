# EXP-023 — Resultados: nivel adaptativo con memoria corta ponderada (issue #4)

Fecha: 2026-12-31 · Preregistro: [EXP-023-preregistro.md](EXP-023-preregistro.md) (commit `647bd1e`, anterior al código de evaluación y a cualquier resultado) · Código: `src/exp023_nivel_adaptativo.py` · Resultados completos: [EXP-023-results.json](EXP-023-results.json).

**Resultado: la hipótesis principal no se cumple.** La memoria ponderada no achica la brecha de nivel en 2020–2025 (A1). Sí empata con el modelo congelado en el total (A2) y le gana a B0 y a MH (A3). El modelo congelado no cambia.

## Muestra

Las mismas filas de `data/exp011_panel.csv` que EXP-021 y EXP-022. Prueba 1990–2025: 5.551 países-año y 109 golpes. Período reciente 2020–2025: 934 países-año y 17 golpes.

## Hipótesis preespecificadas

| Hipótesis | MXm_ew | Referencia | ¿Cumplida? |
|---|---|---|---|
| A1: menor brecha media anual de nivel en 2020–2025 | 0,83 puntos | MXm_r5: 0,78 puntos | **No** |
| A2: no inferior a MXm_r5 en Brier, 1990–2025 (margen +0,0002) | Δ −0,00001, IC [−0,00008; +0,00005] | | Sí |
| A3: le gana a B0 y a MH en Brier, 1990–2025 | vs B0 [−0,00192; −0,00118] · vs MH [−0,00148; −0,00081] | | Sí |

## 1990–2025

| Modelo | Brier | AUC | O/E [IC 95 %] |
|---|---|---|---|
| B0 | 0,02007 | 0,604 | 0,40 [0,32; 0,48] |
| MH | 0,01966 | 0,706 | 0,42 [0,34; 0,51] |
| MXm_c | 0,01854 | 0,845 | 0,84 [0,68; 1,02] |
| MXm_r5 (congelado) | 0,01854 | 0,850 | 0,84 [0,68; 1,01] |
| **MXm_ew** | **0,01853** | **0,852** | 0,81 [0,66; 0,98] |
| MXm_r3 (secundario) | 0,01858 | 0,849 | 0,82 [0,67; 1,00] |

## 2020–2025 (período secundario)

| Modelo | Brier | AUC | O/E [IC 95 %] | Brecha media anual |
|---|---|---|---|---|
| MXm_c | 0,01724 | 0,894 | 1,57 [0,92; 2,44] | 0,82 puntos |
| MXm_r5 (congelado) | 0,01732 | 0,887 | 1,23 [0,73; 2,13] | **0,78 puntos** |
| MXm_ew | **0,01720** | 0,891 | **1,09** [0,67; 1,81] | 0,83 puntos |
| MXm_r3 | 0,01736 | 0,879 | 1,03 [0,58; 1,87] | 0,95 puntos |

MXm_ew contra MXm_r5 en Brier, 2020–2025: IC [−0,00037; +0,00004], incluye 0.

### Año por año (probabilidad media)

| Año | Golpes | Tasa observada | MXm_r5 | MXm_ew | MXm_r3 |
|---|---|---|---|---|---|
| 2019 | 2 | 1,3 % | 1,2 % | 1,1 % | 0,8 % |
| 2020 | 1 | 0,6 % | 1,0 % | 1,2 % | 1,0 % |
| 2021 | 6 | 3,8 % | 1,0 % | 1,3 % | 1,1 % |
| 2022 | 2 | 1,3 % | 1,5 % | 1,9 % | 2,1 % |
| 2023 | 3 | 1,9 % | 1,6 % | 1,8 % | 2,1 % |
| 2024 | 2 | 1,3 % | 2,1 % | 2,1 % | 2,6 % |
| 2025 | 3 | 2,0 % | 1,8 % | 1,7 % | 1,6 % |

## Lectura

- **El total sale más parejo, pero cada año no.** En 2020–2025, MXm_ew predice casi la cantidad justa de golpes (O/E 1,09 contra 1,23). Pero la brecha año por año no baja. Reacciona más rápido después de 2021 y se pasa en 2022, cuando la ola afloja (1,9 % predicho contra 1,3 % observado). Lo que gana en 2021 lo pierde en 2022.
- **La memoria más corta lo empeora.** MXm_r3 sigue todavía más al último año y tiene la peor brecha (0,95 puntos).
- **Ninguno anticipa 2021.** El mejor predijo 1,3 % y hubo 3,8 %. Esto confirma lo que ya decía EXP-009.
- En el total de 1990–2025, los tres métodos de recalibración (r5, ew y r3) dan prácticamente lo mismo. La elección entre ellos no mueve el Brier ni el AUC.
- **Conclusión para el issue #4:** con memoria más corta o ponderada, el nivel reacciona antes a un cambio de tendencia, pero también se pasa cuando la tendencia se revierte. Mirando solo los errores pasados, ese costo no se puede evitar. Para mejorar la calibración en los cambios de tendencia haría falta información nueva que anticipe la ola, como el contagio regional, y no otra regla de recalibración.

## Límites

2020–2025 ya se había mirado en EXP-009 y EXP-021, así que la evidencia es débil en cualquier dirección. Con 17 golpes, la brecha de nivel tiene mucho ruido. El modelo congelado (EXP-013) y los rankings de EXP-014 y EXP-016 no cambian.

## Reproducir

```bash
python -m unittest discover -s tests
python src/exp023_nivel_adaptativo.py
```
