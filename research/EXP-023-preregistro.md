# EXP-023 — Preregistro: nivel adaptativo con memoria corta ponderada (issue #4)

Fecha de registro: 2026-12-31 · Issue #4 · Estado: **preespecificado, no ejecutado**. Se publica antes de escribir el código de evaluación y de calcular cualquier predicción de los modelos nuevos.

## Por qué

EXP-021 dejó abierto un solo punto del issue #4: la calibración **cuando cambia la tendencia**. El modelo congelado (MXm_r5) recalibra el intercepto con sus errores de los 5 años previos, todos con el mismo peso. En 2020–2025, con la ola de golpes del Sahel, pasó a subestimar (O/E 1,23) porque los años tranquilos de 2015–2019 pesan lo mismo que los de la suba. EXP-009 ya mostró que una ventana más corta reacciona antes, a cambio de más ruido.

La idea: usar una memoria más larga, pero que pese más lo reciente. Así el nivel puede reaccionar más rápido a un cambio sin quedar a merced de un solo año.

## Datos y modelo base

- Panel: `data/exp011_panel.csv` (el mismo de EXP-013, EXP-021 y EXP-022), sin cambios.
- Modelo base: MXm, con las mismas variables, ridge y estandarización que `src/exp013_modelo_congelado.py`, que **no se modifica**. Entrenamiento 1960–1989; prueba 1990–2025.

## Modelos nuevos (forma funcional y k declarados acá)

Para cada año de prueba t, se ajusta un desplazamiento del intercepto `a_t` que maximiza la verosimilitud ponderada de σ(logit(p̂) + a_t) sobre las filas de los años t−k..t−1, con penalización ridge 1 sobre `a_t` (la misma que EXP-009). Solo se usan años anteriores a t: ninguna tendencia se ajusta con el año que se predice.

- **MXm_ew (primario):** k = 10 años y peso por año `w_y = 0,5^((t−1−y)/2)`. Es una vida media de 2 años: el año t−1 pesa 1, el t−3 pesa 0,5, el t−5 pesa 0,25 y el t−10 pesa 0,04.
- **MXm_r3 (secundario):** k = 3 años, todos con el mismo peso. Es el método de EXP-009 con una ventana más corta.

Referencias, sobre las mismas filas: B0, MH, MXm (sin corrección), MXm_c (tasa global de 10 años, EXP-004) y **MXm_r5 (el congelado)**.

## Hipótesis

IC 95 % por bootstrap de bloques anuales, con 1.000 réplicas y semilla 20261111.

- **A1 (el punto abierto del issue):** en 2020–2025, la brecha media anual de nivel, que es el promedio de |p̄_t − tasa_t| sobre los 6 años, es menor para MXm_ew que para MXm_r5.
- **A2 (no perder en el total):** en 1990–2025, el Δ Brier(MXm_ew − MXm_r5) tiene su extremo superior del IC por debajo de +0,0002. Es un margen de no inferioridad de cerca del 1 % del Brier.
- **A3:** en 1990–2025, MXm_ew le gana a B0 y a MH en Brier, con IC que excluye 0.

Se reportan además, como en EXP-021, la razón O/E con IC por década, la calibración por quintiles de riesgo en 1990–2025, el AUC y la tabla año por año de 2016 a 2025. MXm_r3 se reporta con las mismas medidas, pero no tiene hipótesis propia.

## Regla

Un resultado favorable **no** cambia el modelo congelado (EXP-013) ni los rankings de EXP-014 y EXP-016. Si MXm_ew sale bien, habría que congelarlo aparte y probarlo de forma prospectiva con 2026 y 2027 (EXP-017).

## Límites declarados

- 2020–2025 ya se miró en EXP-009 y EXP-021, y la vida media de 2 años se eligió sabiendo que MXm_r5 reacciona lento ahí. Un resultado favorable en A1 es **evidencia débil**.
- Con 17 golpes en 2020–2025, la brecha de nivel tiene mucho ruido. A1 se evalúa como estimación puntual, sin IC.
- Ningún método que mire solo hacia atrás puede anticipar un salto como el de 2021: lo máximo que puede hacer es reaccionar antes después del salto.
