# EXP-020 — Resultados: peso material de los militares (COW NMC v7)

Fecha: 2026-12-19 · Preregistro: [EXP-020-preregistro.md](EXP-020-preregistro.md) (commit `aa6864e`, anterior a cualquier resultado) · Código: `src/exp020_nmc.py` · Resultados completos: [EXP-020-results.json](EXP-020-results.json).

**Resultado: negativo.** El gasto militar por habitante y los soldados por habitante no le agregan nada a MXm_c. La medida institucional de V-Dem ya captura el peso de los militares, y la medida material no la reemplaza.

## Muestra

Filas de `data/exp011_panel.csv` con ambos datos de NMC en t−1, años 1960–2023: 8.352 países-año con 319 golpes. Quedaron afuera por falta de dato 582 filas, con 21 golpes (3,6 %, una tasa parecida al 3,8 % de la muestra). Las unidades y el código de faltante (−9) se comprobaron en `NMC_Documentation_v7.pdf`: coinciden con lo preregistrado.

## Hipótesis preespecificadas (1990–2023: 4.811 obs., 94 golpes; IC 95 % por bootstrap de bloques anuales, 1.000 réplicas)

| Hipótesis | Δ | IC 95 % | ¿Cumplida? |
|---|---|---|---|
| N1: Brier(MXmn_c) < Brier(MXm_c) | −0,00002 | [−0,00004; +0,00001] | No |
| N2: AUC(MXmn_c) > AUC(MXm_c) | −0,001 | [−0,002; +0,001] | No |
| N3: MXmn_c le gana a B0 y a MH en Brier | vs B0 [−0,00199; −0,00103] · vs MH [−0,00150; −0,00069] | | Sí, pero lo hereda de MXm_c |

| Modelo | Brier | AUC | Tipo |
|---|---|---|---|
| B0 | 0,02001 | 0,619 | preespecificado |
| MH | 0,01956 | 0,690 | preespecificado |
| MXm_c | 0,01850 | 0,850 | preespecificado |
| MXmn_c | 0,01848 | 0,849 | preespecificado |
| MXm + gasto solo | 0,01849 | 0,849 | exploratorio |
| MXm + personal solo | 0,01852 | 0,848 | exploratorio |
| MXm sin `mil_lag`, con NMC | 0,01865 | 0,823 | exploratorio |

Período secundario 2014–2023 (1.361 obs., 18 golpes): MXm_c tiene Brier 0,01254 y AUC 0,877; MXmn_c, 0,01256 y 0,876. Tampoco hay diferencia.

## Lectura

- Los coeficientes estandarizados con datos de 1960–1989 son: gasto −0,15, personal +0,02 y poder militar institucional (V-Dem) +0,50. Gastar más por habitante va, si acaso, con *menos* golpes. Lo más probable es que eso refleje riqueza y capacidad estatal, que el log del PIB ya cubre.
- Exploratorio: sacar la medida institucional y poner las materiales en su lugar empeora el AUC de 0,850 a 0,823. Lo que predice golpes es que los militares estén *en el gobierno*, no cuánto se gasta en ellos.
- No se publica ningún valor de NMC país por país; el JSON tiene solo métricas agregadas.

## Límites

1990–2023 ya se había usado para elegir las variables de MXm. El gasto militar de los regímenes opacos se estima con mucho error. Los modelos congelados (EXP-013 y EXP-016) no cambian.
