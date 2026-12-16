# EXP-019 — El modelo no anticipa el inicio de conflictos armados internos

Fecha: 2026-12-16 · Estado: **ejecutado** según el [preregistro](EXP-019-preregistro.md) (commit `ceb62c9`) · [Resultados JSON](EXP-019-results.json)

## Qué se probó

Si el modelo de golpes del laboratorio, con sus mismas variables más los años de conflicto previo, anticipa el **inicio de un conflicto armado interno** (UCDP Onset 25.1: `onset2`, el primer año de conflicto tras al menos dos años de paz). Entrenamiento 1960–1989, prueba 1990–2024.

## Resultados (1990–2024: 5.398 países-año, 108 inicios; entrenamiento: 84)

| Modelo | Brier | AUC | IC 95 % Δ vs B0 | IC 95 % Δ vs MHo |
|---|---|---|---|---|
| B0 · tasa histórica | 0,01962 | 0,516 | — | [−0,00001; +0,00001] |
| MHo · años de conflicto previo | 0,01961 | 0,447 | [−0,00001; +0,00001] | — |
| MO (sin corrección) | 0,01950 | 0,677 | [−0,00028; +0,00003] | [−0,00028; +0,00003] |
| **MO_c** (preregistrado) | 0,01952 | 0,673 | [−0,00024; +0,00004] | [−0,00024; +0,00005] |

| Hipótesis preregistrada | Resultado |
|---|---|
| O1: mejor que B0 | **No cumplida** |
| O2: mejor que MHo | **No cumplida** |
| O3: AUC ≥ 0,70 | **No cumplida** (0,673) |

## Episodios

- **Mejor anticipados** (puesto en su año): Costa de Marfil 2002 y 2011 (1.º), Senegal 1990, Congo-Kinshasa 1996 y Haití 2004 (3.º), Bangladés 2005 y Mauritania 2010 (4.º).
- **No vistos:** Uzbekistán 2004 (142.º de 155), Uzbekistán 1999, Azerbaiyán 2020, España 1991, Egipto 1993, Tayikistán 2018 y Angola 2007 (puestos 120 a 131).

## Interpretación

1. **Resultado negativo en las tres hipótesis.** Las variables que sirven para golpes ordenan algo el riesgo de guerra civil (AUC 0,67), pero no mejoran las probabilidades ni llegan al umbral fijado.
2. **La historia de conflicto juega al revés.** MHo tiene AUC por debajo de 0,5: el coeficiente de los años de conflicto previo es negativo (−0,25). Tiene una explicación mecánica: el evento exige dos años de paz previos, así que un país en guerra permanente no puede tener un «inicio». No es un hallazgo sobre el mundo, sino sobre cómo se define el evento.
3. **Lo que más pesa** son la polarización (+0,33), la movilización (+0,33) y el PIB bajo (−0,36), no el poder militar (−0,10). Es otro mecanismo que el de los golpes.
4. Para pronosticar conflictos haría falta un modelo pensado para eso, con otras variables (grupos étnicos excluidos, vecinos en guerra, terreno), no una transferencia del de golpes.

## Límites

- Es una prueba de transferencia: el modelo no se diseñó para conflictos.
- UCDP cuenta conflictos desde 25 muertes en combate al año, así que mezcla insurgencias chicas con guerras grandes.
- Asociación predictiva, no causal.

## Reproducir

```bash
curl -L -o _fuentes/ucdp/ucdp-intrastate-country-onset-251.csv https://ucdp.uu.se/downloads/onset/ucdp-intrastate-country-onset-251.csv
curl -L -o _fuentes/ucdp/ucdp-prio-acd-261-csv.zip https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip
python src/exp019_inicio_conflicto.py
```
