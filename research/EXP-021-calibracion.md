# EXP-021 — Calibración del modelo congelado (issue #4)

Fecha: 2026-12-20 · Tipo: **descriptivo**. No se ajusta ni se elige ningún modelo nuevo: se mide qué tan bien calibradas están las probabilidades del modelo congelado de EXP-013 (`src/exp013_modelo_congelado.py`, sin modificar) y de sus comparaciones. Código: `src/exp021_calibracion.py` · Datos: [EXP-021-results.json](EXP-021-results.json).

**O/E** = golpes observados / golpes esperados (suma de probabilidades). 1 es calibración perfecta en el total; menos de 1 = el modelo sobreestima; más de 1 = subestima. IC 95 % por bootstrap de bloques anuales (1.000 réplicas, semilla 20261111).

## Calibración en el total, por década

| Período | Golpes | B0 | MH | MXm (sin corrección) | MXm_c | MXm_r5 (congelado) |
|---|---|---|---|---|---|---|
| 1990–1999 | 48 | 0,53 [0,39; 0,67] | 0,61 [0,45; 0,77] | 0,50 [0,37; 0,64] | 0,72 [0,53; 0,92] | 0,79 [0,58; 1,00] |
| 2000–2009 | 25 | 0,32 [0,19; 0,46] | 0,34 [0,21; 0,50] | 0,30 [0,18; 0,44] | 0,72 [0,46; 1,00] | 0,79 [0,49; 1,16] |
| 2010–2019 | 19 | 0,28 [0,18; 0,38] | 0,28 [0,18; 0,39] | 0,24 [0,15; 0,32] | 1,04 [0,65; 1,42] | 0,80 [0,50; 1,10] |
| 2020–2025 | 17 | 0,47 [0,28; 0,70] | 0,43 [0,25; 0,64] | 0,34 [0,20; 0,49] | 1,57 [0,92; 2,44] | 1,23 [0,73; 2,13] |
| **1990–2025** | **109** | 0,40 [0,32; 0,48] | 0,42 [0,34; 0,51] | 0,35 [0,28; 0,43] | 0,84 [0,68; 1,02] | 0,84 [0,68; 1,01] |

## Calibración por quintiles de riesgo, 1990–2025 (5.551 países-año)

Probabilidad media del modelo → tasa observada (golpes).

| Quintil | MXm (sin corrección) | MXm_c | MXm_r5 (congelado) | MH |
|---|---|---|---|---|
| Q1 | 0,65 % → 0,18 % (2) | 0,19 % → 0,00 % (0) | 0,20 % → 0,00 % (0) | 3,86 % → 1,80 % (20) |
| Q2 | 1,62 % → 0,18 % (2) | 0,52 % → 0,27 % (3) | 0,55 % → 0,27 % (3) | 3,86 % → 0,99 % (11) |
| Q3 | 3,48 % → 0,36 % (4) | 1,11 % → 0,81 % (9) | 1,19 % → 0,45 % (5) | 3,86 % → 0,81 % (9) |
| Q4 | 6,44 % → 2,34 % (26) | 2,23 % → 1,53 % (17) | 2,34 % → 1,89 % (21) | 3,86 % → 0,54 % (6) |
| Q5 | 15,61 % → 6,75 % (75) | 7,69 % → 7,20 % (80) | 7,46 % → 7,20 % (80) | 7,85 % → 5,67 % (63) |

Brier y AUC en 1990–2025: MXm_r5 0,01854 y 0,850; MXm_c 0,01854 y 0,845; MXm 0,02095 y 0,849; MH 0,01966 y 0,706; B0 0,02007 y 0,604.

## Lectura

- **Sin corrección de nivel, todos sobreestiman mucho.** B0, MH y MXm predicen entre 2 y 3 veces más golpes que los que hubo, porque aprenden la tasa alta de 1960–1989. Era el problema original del issue #4.
- **Las correcciones lo resuelven casi del todo en el agregado.** El modelo congelado (MXm_r5) predice 130 golpes contra 109 observados (O/E 0,84; el IC roza el 1). En el quintil de mayor riesgo, que concentra 80 de los 109 golpes, la calibración es muy buena: 7,46 % predicho contra 7,20 % observado.
- **Los quintiles bajos siguen algo sobreestimados.** En Q1 a Q3 el modelo predice entre 2 y 3 veces más de lo observado, aunque en números absolutos son pocos casos.
- **El punto débil sigue siendo el cambio de tendencia.** En 2020–2025 la ola de golpes del Sahel hizo que los modelos corregidos **subestimen**: O/E 1,23 para MXm_r5 y 1,57 para MXm_c. En el quintil de mayor riesgo, MXm_r5 predijo 4,35 % y hubo 7,49 %. Los IC incluyen el 1 (solo 17 golpes y 6 años), así que no es concluyente, pero coincide con lo visto en EXP-009.
- La recalibración con los errores de los últimos 5 años (r5) reacciona algo más rápido que la tasa de 10 años (O/E 1,23 contra 1,57 en 2020–2025), a cambio de quedar un poco baja en 2010–2019 (0,80 contra 1,04).

## Límites

Descriptivo y sobre años ya usados para elegir el modelo: no es validación. Con 17 golpes en 2020–2025 los quintiles de ese período tienen mucho ruido (detalle en el JSON). La prueba real es la evaluación prospectiva de los rankings de 2026 y 2027 (EXP-017).
