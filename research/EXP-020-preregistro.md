# EXP-020 — Preregistro: peso material de los militares (COW NMC v7) como predictor de golpes

Fecha de registro: 2026-12-18 · Estado: **preespecificado, no ejecutado**. Se publica antes de construir el panel y de calcular cualquier predicción.

## Por qué

En EXP-011 la única variable que mejoró el modelo fue el peso **institucional** de los militares en el Ejecutivo (V-Dem, `mil_lag`). La pregunta ahora es si el peso **material** —cuánto gasta un país en sus fuerzas armadas y cuántos soldados tiene por habitante— agrega información. La fuente es COW National Material Capabilities v7 ([FUENTE-COW-NMC.md](FUENTE-COW-NMC.md), SHA-256 `07b7396c…be51a9`), que llega hasta 2022.

## Variables nuevas (de t−1)

A partir de `NMC-70-abridged.csv` (código `ccode`, el mismo que la columna `cow` del panel):

- `milper_lag` = log(1 + soldados cada 1.000 habitantes) en t−1, es decir log(1 + 1000 · `milper` / `tpop`) (ambas columnas en miles).
- `milex_lag` = percentil del gasto militar por habitante (`milex` / `tpop`) en t−1 **dentro de ese mismo año**, entre todos los países de NMC con dato ese año (0 a 1; empates con el percentil medio). Se usa el percentil del año y no el valor en dólares porque `milex` está en dólares corrientes: con el valor bruto, la inflación haría que todo el período de prueba quede fuera del rango del entrenamiento. El percentil de t−1 solo usa datos de t−1, así que no hay fuga de información futura.

Los valores faltantes de NMC (código −9, o `tpop` faltante o cero) dejan la fila sin dato. Las unidades y el código de faltante se comprueban contra `NMC_Documentation_v7.pdf` al construir el panel; si difieren de lo dicho acá, se documenta y se corrige solo la lectura, no el diseño.

## Panel y modelos

`data/exp011_panel.csv` (V-Dem, 1960–2025) más las dos columnas, **solo las filas con ambos datos de NMC** (análisis de casos completos). Todos los modelos se ajustan y evalúan sobre esas mismas filas. Como NMC termina en 2022, el período de prueba es 1990–2023.

Entrenamiento 1960–1989; prueba 1990–2023; logística por Newton con ridge 1, estandarizada con los momentos del entrenamiento; nivel con la corrección de EXP-004 (k = 10).

- **MXm_c:** el mejor modelo actual (E, P, I, log PIB, golpes previos, poder militar institucional, movilización).
- **MXmn_c:** MXm_c más `milex_lag` y `milper_lag`.
- B0 y MH.

## Hipótesis (1990–2023, bootstrap de bloques anuales, 1.000 réplicas, semilla 20261111)

- **N1:** Brier(MXmn_c) < Brier(MXm_c), IC del Δ que excluye 0.
- **N2:** AUC(MXmn_c) > AUC(MXm_c), IC que excluye 0.
- **N3:** MXmn_c le gana a B0 y a MH en Brier, IC que excluye 0.

Secundario: 2014–2023. Exploratorio (rotulado así): cada variable por separado; y las dos variables **sin** `mil_lag` (¿la medida material reemplaza a la institucional?).

## Publicación

Por las condiciones de COW, no se publica el panel con las columnas de NMC ni ningún valor país por país: solo métricas agregadas (Brier, AUC, IC, coeficientes estandarizados, cantidad de filas y golpes). El panel con NMC se genera en `_fuentes/` (ignorado por git).

## Regla

Un resultado favorable **no** cambia los modelos congelados (EXP-013, EXP-016) ni sus rankings. Además NMC termina en 2022 y no sirve para un ranking de 2026 o 2027; un modelo con estas variables solo podría congelarse si COW publica años más recientes, y con preregistro aparte.

## Límites declarados

- 1990–2023 ya se usó para elegir las variables de MXm: evidencia débil si sale favorable.
- Casos completos: si los países sin dato de NMC tienen otra tasa de golpes, los resultados valen para la muestra con dato, no para todos.
- El gasto militar de países con régimen opaco se estima con mucho error en NMC.
- El percentil por año borra los cambios mundiales de nivel (por ejemplo, el fin de la Guerra Fría); solo mide la posición relativa del país.
