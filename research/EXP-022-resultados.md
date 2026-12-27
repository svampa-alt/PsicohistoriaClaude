# EXP-022 — Resultados: inflación (Banco Mundial) como predictor de golpes

Fecha: 2026-12-27 · Preregistro: [EXP-022-preregistro.md](EXP-022-preregistro.md) (commit `1a36285`, anterior a la descarga y a cualquier resultado) · Código: `src/exp022_inflacion.py` · Resultados completos: [EXP-022-results.json](EXP-022-results.json).

**Resultado: negativo.** La inflación del año anterior no le agrega nada a MXm_c, ni como variable continua ni como señal de inflación alta.

## Fuente

`FP.CPI.TOTL.ZG` de la API del Banco Mundial (actualizada por el Banco el 2026-12-16), 17.556 países-año, 11.545 con dato (1960–2025). SHA-256 `0691e0cecc8ac6c9b38dfa95dce9ac7ac619c3a8bfbff92037360642b94a8e8f`. El archivo queda en `_fuentes/worldbank/` y no se publica país por país (licencia no verificada).

## Muestra

Las mismas 9.240 filas de `data/exp011_panel.csv` (345 golpes). Hay 1.851 filas sin dato de inflación en t−1, 1.301 de ellas en el entrenamiento. En esas filas la tasa de golpes es 6,0 %, contra 3,2 % en las filas con dato: la falta de dato marca fragilidad, como se había anticipado. Hay 845 filas con inflación de más de 20 % en t−1, con tasa de golpes de 5,6 %.

## Hipótesis preespecificadas (1990–2025: 5.551 obs., 109 golpes; IC 95 % por bootstrap de bloques anuales, 1.000 réplicas)

| Hipótesis | Δ | IC 95 % | ¿Cumplida? |
|---|---|---|---|
| I1: Brier(MXmi_c) < Brier(MXm_c) | −0,00003 | [−0,00008; +0,00003] | No |
| I2: AUC(MXmi_c) > AUC(MXm_c) | −0,001 | [−0,004; +0,002] | No |
| I3: MXmi_c le gana a B0 y a MH en Brier | vs B0 [−0,00201; −0,00116] · vs MH [−0,00154; −0,00080] | | Sí, pero lo hereda de MXm_c |

| Modelo | Brier | AUC | Tipo |
|---|---|---|---|
| B0 | 0,02007 | 0,604 | preespecificado |
| MH | 0,01966 | 0,706 | preespecificado |
| MXm_c | 0,01854 | 0,845 | preespecificado |
| MXmi_c | 0,01852 | 0,844 | preespecificado |
| MXm + inflación de más de 20 % | 0,01851 | 0,844 | exploratorio |

Período secundario 2020–2025 (934 obs., 17 golpes): MXm_c y MXmi_c dan los dos Brier 0,01724; AUC 0,894 y 0,893.

Exploratorio, solo las 5.001 filas de prueba con dato observado (93 golpes): Brier 0,01787 contra 0,01786; AUC 0,847 en los dos.

## Lectura

- Los coeficientes estandarizados (entrenamiento 1960–1989) son −0,06 para la inflación y +0,09 para la falta de dato. Son chicos al lado del poder militar institucional (+0,48) y los golpes previos (+0,35).
- La inflación alta va con más golpes en bruto (5,6 % contra 3,7 % del total). Pero los países con inflación alta ya son pobres, frágiles y con historia de golpes, y el modelo ya lo sabe.
- Es el cuarto resultado negativo seguido (EXP-018, EXP-020, EXP-022, más EXP-019 en otra familia): las variables estructurales «clásicas» ya no agregan información a MXm_c.

## Límites

1990–2025 ya se había usado para elegir las variables de MXm. Los datos del Banco Mundial se revisan hacia atrás. Los modelos congelados (EXP-013 y EXP-016) no cambian.
