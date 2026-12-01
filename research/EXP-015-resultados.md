# EXP-015 — El modelo con rezago de dos años supera a los baselines

Fecha: 2026-12-01 · Estado: **ejecutado** según el [preregistro](EXP-015-preregistro.md) (commit `cb24b26`) · [Resultados JSON](EXP-015-results.json)

## Qué se probó

Si el modelo congelado de EXP-013 sigue superando a los baselines cuando **todas** sus variables tienen dos años de antigüedad (datos de t−2 para pronosticar t). Ese es el horizonte que hace falta para ensayar 2027 con los datos de 2025.

## Resultados (1990–2025: 5.517 países-año, 109 eventos)

| Modelo | Brier | AUC | p media | IC 95 % Δ vs B0 | IC 95 % Δ vs MH2 |
|---|---|---|---|---|---|
| B0 · tasa histórica | 0,02013 | 0,606 | 4,8 % | — | [−0,00007; +0,00045] |
| MH2 · golpes previos (t−11..t−2) | 0,01995 | 0,687 | 4,8 % | [−0,00045; +0,00007] | — |
| MXm2 (sin recalibrar) | 0,02174 | 0,828 | 5,7 % | [+0,00082; +0,00236] | [+0,00103; +0,00238] |
| **MXm2_r5** | **0,01902** | **0,833** | 2,4 % | **[−0,00141; −0,00082]** | **[−0,00131; −0,00059]** |
| MXm_r5 con rezago 1 (referencia) | 0,01865 | 0,851 | 2,35 % | [−0,00187; −0,00114] | [−0,00171; −0,00096] |

| Hipótesis preregistrada | Resultado |
|---|---|
| L1: mejor que B0 | **Cumplida** |
| L2: mejor que MH2 | **Cumplida** |
| L3: costo del año extra (descriptivo) | Brier +0,00037 (IC [+0,00011; +0,00067]) y AUC −0,018 respecto del rezago 1 |

## Decisión (regla fijada en el preregistro)

L1 y L2 se cumplen, así que **corresponde congelar MXm2_r5 y publicar un ranking de riesgo para 2027** con datos de 2025, como juego estadístico. Eso se hará en la próxima corrida, como experimento aparte (EXP-016), sin tocar este código.

## Interpretación

1. Mirar un año más atrás cuesta, y el costo es medible: algo de precisión y algo de orden (AUC 0,833 contra 0,851).
2. Aun así, el modelo sigue superando a la tasa histórica y a los golpes previos con el mismo horizonte de información.
3. Sin la recalibración del nivel, el modelo de rezago 2 pierde contra B0: corregir el nivel sigue siendo indispensable.

## Límites

- 1990–2025 ya se había usado para elegir las variables de MXm: evidencia débil, aunque el rezago 2 nunca se había probado.
- Una fila entra al panel de rezago 2 solo si el país también tiene fila en t−1; eso depende de que haya datos en ese año, una selección leve.
- B0 usa la tasa de todos los años anteriores a t, incluido t−1. Es más información que la del modelo, así que la comparación es conservadora.

## Reproducir

```bash
python -m unittest discover -s tests
python src/exp015_rezago2.py
```
