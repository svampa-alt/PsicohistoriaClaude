# EXP-018 — El conflicto armado no agrega información para predecir golpes

Fecha: 2026-12-14 · Estado: **ejecutado** según el [preregistro](EXP-018-preregistro.md) (commit `643a931`) · [Resultados JSON](EXP-018-results.json)

## Qué se probó

Si agregar al mejor modelo actual (MXm_c) dos variables de UCDP v26.1 de t−1 mejora el pronóstico de golpes: conflicto armado activo en el país y guerra (al menos 1.000 muertes en combate en el año).

## Dato descriptivo

En el panel, los países-año con un conflicto el año anterior tuvieron golpes el **6,3 %** de las veces, contra **3,2 %** sin conflicto. El conflicto duplica la tasa bruta.

## Resultados (1990–2025, 5.551 países-año, 109 eventos)

| Modelo | Brier | AUC | IC 95 % Δ vs MXm_c |
|---|---|---|---|
| B0 | 0,02007 | 0,604 | [+0,00115; +0,00194] |
| MH | 0,01966 | 0,706 | [+0,00078; +0,00150] |
| MXm_c (actual) | 0,01854 | 0,845 | — |
| **MXmc_c (+ conflicto y guerra)** | 0,01856 | 0,848 | [−0,00005; +0,00008] |
| MXm_conf_c (exploratorio) | 0,01854 | 0,846 | [−0,00002; +0,00002] |
| MXm_war_c (exploratorio) | 0,01855 | 0,845 | [−0,00001; +0,00004] |

| Hipótesis preregistrada | Resultado |
|---|---|
| K1: menor Brier que MXm_c | **No cumplida**: Δ +0,00002, IC [−0,00005; +0,00008] |
| K2: mayor AUC que MXm_c | **No cumplida**: Δ +0,003, IC [−0,001; +0,008] |
| K3: mejor que B0 y MH | Cumplida, pero gracias al resto del modelo |

En 2020–2025 (17 eventos) el modelo con conflicto mejora un poco el Brier (0,01709 contra 0,01724) y el AUC (0,900 contra 0,894), sin significación en ningún caso.

## Interpretación

1. **Negativo, pero informativo.** El conflicto armado está asociado a más golpes, pero esa información ya la tiene el modelo: el peso de los militares en el gobierno, la fragilidad institucional y los golpes previos capturan lo mismo. En el modelo, los coeficientes del conflicto quedan cerca de cero (+0,09 y −0,09 estandarizados).
2. **El mejor modelo sigue siendo MXm_c.** Los modelos congelados y los rankings no cambian.
3. Es el tercer resultado negativo al agregar variables (después de las interacciones en EXP-007 y la demografía en EXP-010). Solo el poder militar (EXP-011) aportó.

## Límites

- 1990–2025 ya se había usado: evidencia débil, aunque en contra.
- Solo se probó el conflicto «en curso». Un experimento distinto podría probar el inicio reciente de un conflicto o la intensidad acumulada; si se hace, tiene que preregistrarse aparte.

## Reproducir

```bash
curl -L -o _fuentes/ucdp/ucdp-prio-acd-261-csv.zip https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip
python src/exp018_conflicto.py
```
