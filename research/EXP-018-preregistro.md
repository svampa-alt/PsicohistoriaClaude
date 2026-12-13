# EXP-018 — Preregistro: conflicto armado (UCDP) como predictor de golpes

Fecha de registro: 2026-12-13 · Estado: **preespecificado, no ejecutado**. Se publica antes de construir el panel y de calcular cualquier predicción.

## Por qué

La guerra civil es uno de los predictores clásicos de golpes: militares fortalecidos y gobiernos debilitados. Hasta ahora el laboratorio no tenía datos de conflicto porque UCDP estaba bloqueado; desde el 2026-12-12 está incorporado ([FUENTE-UCDP.md](FUENTE-UCDP.md), CC BY 4.0, v26.1, SHA-256 `5f951743…c878a`).

## Variables nuevas (de t−1)

A partir del UCDP/PRIO Armed Conflict Dataset v26.1:

- `conf_lag` = 1 si en t−1 hubo al menos un conflicto armado activo **localizado** en el país (`gwno_loc` incluye su código), de cualquier tipo. Un conflicto con varios países en `gwno_loc` cuenta para cada uno.
- `war_lag` = 1 si alguno de esos conflictos tuvo intensidad 2 (al menos 1.000 muertes en combate en el año).

Los códigos Gleditsch-Ward se traducen a COW con la misma tabla de EXP-012 (340→345, 678→679, 260→255). Los países-año sin conflicto valen 0: UCDP es exhaustivo, la ausencia significa «sin conflicto».

## Panel y modelos

`data/exp011_panel.csv` (V-Dem, 1960–2025) más las dos columnas. Entrenamiento 1960–1989; prueba 1990–2025; logística por Newton con ridge 1; nivel con la corrección de EXP-004 (k = 10).

- **MXm_c:** el mejor modelo actual (E, P, I, log PIB, golpes previos, poder militar, movilización).
- **MXmc_c:** MXm_c más `conf_lag` y `war_lag`.
- B0 y MH.

## Hipótesis (1990–2025, bootstrap de bloques anuales, 1.000 réplicas, semilla 20261111)

- **K1:** Brier(MXmc_c) < Brier(MXm_c), IC del Δ que excluye 0.
- **K2:** AUC(MXmc_c) > AUC(MXm_c), IC que excluye 0.
- **K3:** MXmc_c le gana a B0 y a MH en Brier, IC que excluye 0.

Secundario: 2020–2025. Exploratorio (rotulado así): cada variable por separado.

## Regla

Un resultado favorable **no** cambia los modelos congelados (EXP-013, EXP-016) ni sus rankings. Si K1 o K2 se cumplen, un modelo nuevo que incluya conflicto se tendría que preregistrar y congelar aparte.

## Límites declarados

- 1990–2025 ya se usó para elegir las variables de MXm: evidencia débil si sale favorable.
- Los conflictos de baja intensidad (25 a 999 muertes) mezclan situaciones muy distintas.
- Que un golpe y un conflicto empiecen el mismo año no entra al modelo, porque todo es t−1.
