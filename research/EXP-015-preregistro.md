# EXP-015 — Preregistro: modelo con rezago de dos años (para ensayar 2027)

Fecha de registro: 2026-11-30 · Estado: **preespecificado, no ejecutado**. Se publica antes de construir el panel y de calcular cualquier predicción. Plan aprobado por el usuario el 2026-11-30.

## Por qué

El modelo congelado (EXP-013) usa datos de t−1. Para ensayar 2027 haría falta 2026, que V-Dem y el Banco Mundial publican recién en 2027. Un modelo con todas sus explicativas de **t−2** permitiría hacer el ranking de 2027 con los datos de 2025, que ya existen. La pregunta es cuánto se pierde por mirar un año más atrás.

## Especificación (MXm2_r5)

Igual a MXm_r5 de EXP-013, con todo corrido un año:

- **Variables de t−2:** E (crecimiento del PIBpc entre t−3 y t−2), P_v (`v2cacamps`), I_v (`v2x_polyarchy`), log PIBpc, poder militar (`v2x_ex_military`), movilización (`v2cagenmob`). Mismas transformaciones y mismos cuantiles de reescalado que EXP-006 y EXP-011, calculados sobre las filas de entrenamiento.
- **Golpes previos:** años con al menos un intento en t−11..t−2 (no se usa t−1).
- **Logística** por Newton, ridge 1, estandarización con el entrenamiento.
- **Nivel:** recalibración del intercepto (EXP-009) con los errores del modelo en los años t−6..t−2.
- **Universo y fuentes:** los de EXP-011 (Polity5 para la lista de Estados, Maddison 2023 + Banco Mundial, V-Dem v16, Powell & Thyne V2026.08.29). Las filas sin datos de t−2 quedan fuera.

## Comparación (mismas filas)

- **B0:** tasa histórica expansiva.
- **MH2:** logística sobre golpes previos en t−11..t−2 (el baseline de golpes previos con el mismo horizonte de información).
- **MH:** golpes previos estándar (t−10..t−1), como referencia secundaria.
- **MXm_r5 (rezago 1):** para medir el costo del año extra (descriptivo).

Entrenamiento 1960–1989; prueba 1990–2025; bootstrap de bloques anuales, 1.000 réplicas, semilla 20261111.

## Hipótesis (1990–2025)

- **L1:** Brier(MXm2_r5) < Brier(B0), IC del Δ que excluye 0.
- **L2:** Brier(MXm2_r5) < Brier(MH2), IC que excluye 0.
- **L3 (descriptiva):** Δ Brier y Δ AUC de MXm2_r5 contra MXm_r5 de rezago 1.

## Regla de publicación (fijada ahora)

- **Si L1 y L2 se cumplen:** el modelo se congela con hash y se publica un ranking de riesgo para 2027 con datos de 2025, como juego estadístico, igual que EXP-014.
- **Si alguna falla:** se documenta como resultado negativo y **no** se publica ranking de 2027.

## Límites declarados

- 1990–2025 ya se usó para elegir las variables de MXm: evidencia débil, aunque el rezago 2 nunca se probó.
- Con un año más de distancia, se espera peor desempeño; lo que se mide es si sigue superando a los baselines.
