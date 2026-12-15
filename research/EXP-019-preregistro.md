# EXP-019 — Preregistro: inicio de conflicto armado interno (UCDP) como nueva familia de eventos

Fecha de registro: 2026-12-15 · Estado: **preespecificado, no ejecutado**. Se publica antes de construir el panel y de calcular cualquier predicción.

## Por qué

EXP-018 mostró que el conflicto armado no ayuda a predecir golpes. La pregunta inversa es una familia de eventos distinta y central para la hoja de ruta, que pide guerras: ¿el modelo del laboratorio anticipa **el inicio de un conflicto armado interno**?

## Fuentes

- **UCDP Onset Dataset, versión 25.1**, archivo `ucdp-intrastate-country-onset-251.csv` (1946–2024, CC BY 4.0, SHA-256 `e2b59e65…83fe6a`).
- **UCDP/PRIO Armed Conflict Dataset v26.1** (SHA-256 `5f951743…c878a`), para la historia de conflicto.
- Panel base: `data/exp011_panel.csv` (V-Dem), limitado a 1960–2024.

## Evento

`outcome = 1` si en el año t el país tiene `onset2 = 1` en UCDP Onset: inicio de un episodio de conflicto armado interno tras al menos 2 años sin conflicto activo en el país. Códigos Gleditsch-Ward→COW con la tabla de EXP-012.

## Variables (todas de t−1 o antes)

- Las de MXm: E, P, I, log PIB, golpes previos, poder militar, movilización.
- `conf_prev10`: años con conflicto armado activo en el país en t−10..t−1 (ACD v26.1, cualquier tipo, localizado en el país).

## Modelos

Entrenamiento 1960–1989; prueba **1990–2024**. Logística por Newton con ridge 1; nivel con la corrección de EXP-004 (k = 10, aplicada a la tasa de esta familia).

- **B0:** tasa histórica de inicios.
- **MHo:** logística solo sobre `conf_prev10`, el análogo de «golpes previos».
- **MO_c:** MXm + `conf_prev10`, con corrección de nivel.

## Hipótesis (1990–2024, bootstrap de bloques anuales, 1.000 réplicas, semilla 20261111)

- **O1:** Brier(MO_c) < Brier(B0), IC del Δ que excluye 0.
- **O2:** Brier(MO_c) < Brier(MHo), IC que excluye 0.
- **O3:** AUC(MO_c) ≥ 0,70.

Se informa además el puesto de riesgo de cada inicio de la prueba (descriptivo).

## Límites declarados

- Las variables de MXm se eligieron para golpes, no para conflictos: es una prueba de transferencia, no un modelo a medida.
- Un conflicto que empieza en enero se cruza con datos del año anterior que pueden reflejar la crisis previa.
- UCDP cuenta conflictos con al menos 25 muertes en combate en el año, así que los inicios incluyen conflictos chicos.
- Sin pronósticos a futuro: un ranking de conflictos requeriría otro preregistro y congelamiento.
