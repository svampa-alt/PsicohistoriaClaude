# EXP-013 — Modelo congelado para una prueba prospectiva

Fecha de registro: 2026-11-29 · Issue #4 · Estado: **especificación congelada; desempeño histórico calculado como exploratorio; sin pronósticos**.

## Por qué

Todas las ventanas de 1990–2025 ya se usaron para elegir modelos (EXP-004 a 011). La única prueba limpia que queda es **prospectiva**: fijar hoy un modelo, sin tocarlo más, y evaluarlo con los años que todavía no tienen datos publicados, empezando por 2026 cuando Powell & Thyne y V-Dem los publiquen. Este documento deja esa especificación fija y con hash.

**No se calcula ni se publica ningún pronóstico** (decisión del usuario del 2026-11-12). Solo se fija el método.

## Especificación congelada («MXm_r5»)

- **Panel:** el de EXP-011 (`data/exp011_panel.csv`), reconstruido con las mismas reglas cuando haya datos nuevos.
- **Variables (t−1):** E, P_v, I_v, log PIB, golpes previos (años con intento en t−10..t−1), poder militar en el ejecutivo (`v2x_ex_military`) y movilización masiva (`v2cagenmob`, reescalada con los cuantiles de 1960–1989). Sin interacciones (EXP-007) y sin demografía (EXP-010).
- **Modelo:** logística por Newton, ridge 1, estandarización con la media y el desvío de las filas de entrenamiento.
- **Entrenamiento para la prueba prospectiva:** todas las filas disponibles hasta el último año con datos.
- **Nivel:** recalibración del intercepto con los errores del propio modelo en los 5 años previos (EXP-009), ridge 1 sobre el desplazamiento.
- **Prueba prospectiva:** el primer año sin datos al 2026-11-29 (2026), y los siguientes a medida que se publiquen. Se compara con B0 y MH con Brier y AUC. Con un solo año no habrá IC útil: se acumulará año a año.
- **Código:** `src/exp013_modelo_congelado.py`. Su SHA-256 se registra al final de este documento al publicarlo; cualquier cambio posterior invalida la prueba prospectiva y requiere un experimento nuevo.

## Desempeño histórico (EXPLORATORIO)

La combinación se eligió después de ver EXP-009 y EXP-011, así que estos números **no son evidencia**: solo muestran que la especificación congelada no es peor que sus piezas. Entrenamiento 1960–1989, prueba 1990–2025. Ver `research/EXP-013-results.json` y la tabla de abajo.

| Ventana | Modelo | Brier | AUC | p media | IC 95 % Δ vs B0 | IC 95 % Δ vs MH |
|---|---|---|---|---|---|---|
| 1990–2025 (109 eventos) | B0 | 0,02007 | 0,604 | 4,9 % | — | [+0,00012; +0,00071] |
| | MH | 0,01966 | 0,706 | 4,7 % | [−0,00071; −0,00012] | — |
| | MXm_c | 0,01854 | 0,845 | 2,35 % | [−0,00194; −0,00115] | [−0,00149; −0,00078] |
| | **MXm_r5 (congelado)** | **0,01854** | **0,850** | 2,35 % | [−0,00190; −0,00118] | [−0,00148; −0,00081] |
| 2020–2025 (17 eventos) | B0 | 0,01829 | 0,502 | 3,9 % | — | — |
| | MH | 0,01792 | 0,754 | 4,2 % | — | — |
| | MXm_c | 0,01724 | 0,894 | 1,2 % | [−0,00150; −0,00062] | [−0,00116; −0,00028] |
| | **MXm_r5 (congelado)** | 0,01732 | 0,887 | 1,5 % | [−0,00142; −0,00045] | [−0,00106; −0,00024] |

El modelo congelado empata con MXm_c en Brier (IC del Δ [−0,00012; +0,00010] en 1990–2025) y supera a B0 y a MH en las dos ventanas. Se eligió la recalibración rápida en lugar de la corrección k = 10 porque en EXP-009 redujo a la mitad el error de nivel cuando la tendencia cambió (2020–2025), que es el riesgo principal de un año nuevo.

## Registro

- SHA-256 de `src/exp013_modelo_congelado.py`: `90c8aae09e9a94092b595c08aac111745c17562eca99f6c4f2a49f3b926e164b`
- Cualquier modificación de ese archivo, del panel o de las reglas de construcción invalida la prueba prospectiva.
