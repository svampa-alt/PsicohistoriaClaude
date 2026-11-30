# EXP-014 — Ranking de riesgo de golpe para 2026 (juego estadístico)

Fecha de publicación: **2026-11-30** · Estado: **ranking congelado; evaluación pendiente** hasta que Powell & Thyne publique el año 2026 completo.

> Esto es un **juego estadístico**, no una predicción. El ranking dice qué países se parecían más, en 2025, a los que tuvieron golpes en el pasado. No dice qué va a pasar, no es consejo para ninguna decisión real y es mucho más incierto de lo que una lista ordenada aparenta.

## Por qué y con qué permiso

El 2026-11-12 el usuario decidió no hacer pronósticos hasta que un modelo preregistrado superara a los baselines sobre el pasado. Eso se cumplió (EXP-005, EXP-006, EXP-011), y el 2026-11-30 el usuario aprobó este primer ensayo, presentado como ranking de riesgo relativo.

## Método (fijado antes, en EXP-013)

- Modelo congelado **MXm_r5**: `src/exp013_modelo_congelado.py`, SHA-256 `90c8aae09e9a94092b595c08aac111745c17562eca99f6c4f2a49f3b926e164b`, sin cambios desde el 2026-11-29. El script de este ensayo verifica el hash antes de correr.
- Variables de **2025**: tensión económica, polarización, fragilidad institucional, PIB, golpes 2016–2025, poder militar y movilización.
- Entrenamiento con todas las filas 1960–2025 (9240 países-año); nivel recalibrado con los errores de 2021–2025 (desplazamiento -0.350).
- PIB de 2023 a 2025 encadenado desde Maddison 2022 con el crecimiento del Banco Mundial (descarga del 2026-11-30, SHA-256 `8bee1c46bd0ec4fe…`).
- **Ningún dato de 2026 entra al modelo.** Los golpes de 2026 que ya figuran en Powell & Thyne (por ejemplo Níger, agosto de 2026) se excluyen del cálculo.
- 148 países con datos completos.

## Los 20 primeros

| Puesto | País |
|---|---|
| 1 | Madagascar |
| 2 | Sudan-North |
| 3 | Guinea-Bissau |
| 4 | Niger |
| 5 | Mali |
| 6 | Guinea |
| 7 | Burkina Faso |
| 8 | Myanmar (Burma) |
| 9 | Chad |
| 10 | Liberia |
| 11 | Central African Republic |
| 12 | Benin |
| 13 | Bolivia |
| 14 | Malawi |
| 15 | Mozambique |
| 16 | Congo Kinshasa |
| 17 | Cameroon |
| 18 | Comoros |
| 19 | Zimbabwe |
| 20 | Sierra Leone |

Lista completa con la probabilidad relativa de cada país: [data/exp014_ranking_2026.csv](../data/exp014_ranking_2026.csv), SHA-256 `0e042f906d91a401252700ac750895ff21a17c30efb92d7d28389426df4a97b4`.

## Cómo se va a evaluar

Cuando Powell & Thyne publique 2026 completo:

- AUC del ranking: si los países con intento de golpe estaban arriba.
- Brier de las probabilidades contra B0 (tasa histórica) y MH (golpes previos), calculados con el mismo método.
- Puesto de cada país con golpe.

Con un solo año y pocos golpes, el resultado será anecdótico. La prueba vale si se acumula año a año.

## Advertencias

- **No es una prueba ciega del todo:** 2026 ya casi terminó, y algún golpe del año ya es público. El modelo no usa esa información, pero quien lee la lista sí puede conocerla.
- El modelo ordena mejor de lo que calibra: las probabilidades absolutas son poco confiables.
- Los datos de V-Dem y del PIB se revisan después; el ranking usa la versión disponible hoy.
