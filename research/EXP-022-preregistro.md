# EXP-022 — Preregistro: inflación (Banco Mundial) como predictor de golpes

Fecha de registro: 2026-12-27 · Estado: **preespecificado, no ejecutado**. Se publica antes de descargar los datos y de calcular cualquier predicción.

## Por qué

Las crisis económicas agudas son un predictor clásico de golpes. Hasta ahora el modelo solo mide la economía con el nivel del PIB per cápita y su crecimiento (Maddison). La inflación capta otra cosa: el deterioro del salario real y la pérdida de control macroeconómico del gobierno, que golpea sobre todo a los sectores urbanos y a los propios militares.

## Fuente

Banco Mundial, World Development Indicators, indicador `FP.CPI.TOTL.ZG` (inflación anual de precios al consumidor, %), descargado de la API oficial: `https://api.worldbank.org/v2/country/all/indicator/FP.CPI.TOTL.ZG?format=json&date=1958:2025&per_page=20000`. El archivo crudo va a `_fuentes/worldbank/` con su SHA-256 en el manifiesto. Los códigos de país se traducen con la misma función que EXP-010 (`polity_iso`, paquete `countrycode`).

La licencia de los datos del Banco Mundial figura como **no verificada** en [LICENCIAS-FUENTES.md](LICENCIAS-FUENTES.md). Por eso, igual que con COW, no se publica la columna de inflación país por país: solo resultados agregados.

## Variables nuevas (de t−1)

- `infl_lag` = signo(x) · log(1 + |x|), donde x es la inflación de t−1 en %. La transformación comprime las hiperinflaciones y conserva las deflaciones.
- `infl_na_lag` = 1 si falta el dato de t−1. En ese caso `infl_lag` toma la **mediana del entrenamiento** (1960–1989, filas con dato).

Se imputa en lugar de descartar filas porque la cobertura del Banco Mundial en los años sesenta es parcial. Descartar las filas sin dato achicaría y sesgaría el entrenamiento. Así todos los modelos usan exactamente las mismas filas de `data/exp011_panel.csv`.

## Modelos

Entrenamiento 1960–1989; prueba 1990–2025 (el dato de 2024 alcanza para predecir 2025); logística por Newton con ridge 1; nivel con la corrección de EXP-004 (k = 10).

- **MXm_c:** el mejor modelo actual.
- **MXmi_c:** MXm_c más `infl_lag` e `infl_na_lag`.
- B0 y MH.

## Hipótesis (1990–2025, bootstrap de bloques anuales, 1.000 réplicas, semilla 20261111)

- **I1:** Brier(MXmi_c) < Brier(MXm_c), IC del Δ que excluye 0.
- **I2:** AUC(MXmi_c) > AUC(MXm_c), IC que excluye 0.
- **I3:** MXmi_c le gana a B0 y a MH en Brier, IC que excluye 0.

Secundario: 2020–2025. Exploratorio (rotulado así): solo las filas con dato observado; e inflación alta como variable binaria (más de 20 % anual) en lugar de la continua.

## Regla

Un resultado favorable **no** cambia los modelos congelados (EXP-013, EXP-016) ni sus rankings. Un modelo nuevo con inflación tendría que preregistrarse y congelarse aparte.

## Límites declarados

- 1990–2025 ya se usó para elegir las variables de MXm: evidencia débil si sale favorable.
- La falta de dato no es aleatoria: suele coincidir con Estados frágiles o en guerra. `infl_na_lag` puede captar fragilidad y no inflación.
- Los datos del Banco Mundial se revisan hacia atrás: los valores de hoy no son exactamente los que se conocían en su momento.
