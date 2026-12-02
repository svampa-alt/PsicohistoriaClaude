# EXP-016 — Ranking de riesgo de golpe para 2027 (juego estadístico)

Fecha de publicación: **2026-12-02** · Estado: **modelo y ranking congelados; evaluación pendiente** hasta que haya datos de golpes de 2027.

> **Juego estadístico, no predicción.** El ranking ordena los países según cuánto se parecían en 2025 a los que tuvieron golpes en el pasado. No dice qué va a pasar en 2027 ni sirve para ninguna decisión real.

## Por qué existe

El plan aprobado por el usuario el 2026-11-30 decía: si el modelo con rezago de dos años superaba a B0 y a los golpes previos sobre 1990–2025, se congelaba y se publicaba un ranking para 2027. Eso ocurrió en [EXP-015](EXP-015-resultados.md) (L1 y L2 cumplidas).

## Modelo congelado

- Archivo: `src/exp016_modelo_rezago2_congelado.py`, SHA-256 **`606647317afa505ceefcb440bbdb97de8ae3382c0918f5c2fb82a5770d26ea5c`**. No se modifica más: cualquier cambio invalida la prueba.
- Variables de **2025**, es decir t−2 para 2027: tensión económica, polarización, fragilidad institucional, PIB, golpes en 2016–2025, poder militar y movilización.
- Entrenado con todas las filas de rezago 2 disponibles (9074 países-año, resultados 1961–2025). Nivel recalibrado con los errores de 2021–2025 (desplazamiento -0.274).
- Mismos datos de 2025 que EXP-014. **Ningún dato de 2026 entra al cálculo.**

## Los 20 primeros

| Puesto 2027 | País | Puesto en el ranking 2026 (EXP-014) |
|---|---|---|
| 1 | Madagascar | 1 |
| 2 | Niger | 4 |
| 3 | Guinea-Bissau | 3 |
| 4 | Sudan-North | 2 |
| 5 | Mali | 5 |
| 6 | Guinea | 6 |
| 7 | Burkina Faso | 7 |
| 8 | Myanmar (Burma) | 8 |
| 9 | Chad | 9 |
| 10 | Liberia | 10 |
| 11 | Central African Republic | 11 |
| 12 | Benin | 12 |
| 13 | Congo Kinshasa | 16 |
| 14 | Malawi | 14 |
| 15 | Zimbabwe | 19 |
| 16 | Comoros | 18 |
| 17 | Mozambique | 15 |
| 18 | Burundi | 21 |
| 19 | Sierra Leone | 20 |
| 20 | Cameroon | 17 |

Lista completa con la probabilidad relativa de cada uno de los 148 países: [data/exp016_ranking_2027.csv](../data/exp016_ranking_2027.csv), SHA-256 `d57399d803ff22542b0633ea9b2033889fe365f5e449e91cc9bc31d1dde00f8c`.

Los rankings de 2026 y 2027 se parecen mucho porque usan los mismos datos de 2025; cambian el modelo (rezago 1 o 2) y la recalibración.

## Cómo se va a evaluar

Cuando Powell & Thyne publique 2027 completo (no antes de 2028):

- AUC del ranking: si los países con intento de golpe estaban arriba.
- Brier contra B0 y contra los golpes previos (MH2), con el mismo método de EXP-015.
- Puesto de cada país con golpe.

Un solo año es anecdótico: la prueba vale si se acumulan varios.

## Advertencias

- Mirar dos años atrás tiene un costo medido: el orden de riesgo empeora (AUC 0,833 contra 0,851 con rezago 1).
- El modelo ordena mejor de lo que calibra: las probabilidades absolutas no son confiables.
- Lo que el ranking capta sobre todo es la «trampa del golpe»: países con golpes recientes y militares en el poder. Una crisis nueva en un país estable no va a aparecer arriba.
