# Psicohistoria Lab

> **In English.** An open, recreational lab that tests whether simple mathematical models can anticipate real historical events better than naive baselines — inspired by the fictional psychohistory of Asimov's *Foundation*. Latest result (EXP-003): a hand-weighted "collective tension" index ranks coup risk well out of sample (AUC 0.74; 0.80 with extra variables) but is badly calibrated after 1990, so it does **not** beat the historical base rate on Brier score. Only a "recent coups" count does, slightly. Negative results are published as they are. **[Live demo: El Radiante](https://svampa-alt.github.io/PsicohistoriaClaude/)** · [How to contribute](CONTRIBUTING.md)

**Un laboratorio abierto de exploración matemática de la historia y del comportamiento colectivo, inspirado en la psicohistoria ficticia de la saga *Fundación* de Isaac Asimov.**

## Último hallazgo

**EXP-003 (2026-11-11): el índice T ordena bien el riesgo de golpe de Estado, pero no le gana a la tasa histórica.** Con los pesos de EXP-001 sin ajustar, entrenando con 1960–1989 y pronosticando desde 1990 (3.175 países-año, 74 con intento de golpe):

| Modelo | Brier | vs B0 | AUC |
|---|---|---|---|
| B0 · tasa histórica | 0,02370 | — | 0,640 |
| MH · golpes en los 10 años previos | **0,02313** | **+2,4 %** (IC excluye 0) | 0,687 |
| MT · logística sobre T | 0,02607 | −10,0 % | 0,740 |
| MX · E, P, I, PIB, historia e interacciones | 0,02446 | −3,2 % | **0,801** |

T discrimina (AUC 0,74) pero sobreestima: los golpes cayeron de 6,4 % a 2,3 % de los países por año después de 1990. Es un **resultado negativo en calibración** y no valida la psicohistoria. Salvedades importantes: el PIB termina en 2010 (prueba efectiva 1990–2011) y el evento «URSS 1991» es el intento de golpe, no la disolución.

**Último, EXP-011 (2026-11-25):** el peso de los militares en el gobierno (V-Dem) mejora el orden de riesgo de golpe fuera de muestra: AUC 0,845 contra 0,818, con intervalo que excluye cero. Después de dos resultados negativos al agregar variables, es la primera que aporta. [Informe EXP-011](research/EXP-011-resultados.md).

**EXP-006 (2026-11-18):** con V-Dem (polarización continua) y probado en la nueva ola de golpes 2020–2025, el modelo corregido le gana a la tasa histórica y, por primera vez, al modelo de golpes previos con la misma corrección: el índice aporta algo más que la tasa base (AUC 0,861). Pero subestima la ola (predice 0,95 % cuando hubo 1,8 %) y no le gana al modelo de golpes previos sin corregir. Seis años, resultado frágil. [Informe EXP-006](research/EXP-006-resultados.md).

**Confirmación, EXP-005 (2026-11-16):** con fuentes actualizadas y en años nunca evaluados (2012–2019, 14 golpes), el modelo preregistrado MX_c le gana a la tasa histórica (Brier 0,01103 contra 0,01211) y al de golpes previos, con intervalos que excluyen cero. Pero el de golpes previos con la misma corrección empata: la ganancia es de la tasa base, y el índice aporta sobre todo orden (AUC 0,805 contra 0,561). Son solo 8 años: resultado favorable pero frágil. [Informe EXP-005](research/EXP-005-confirmacion.md).

**Novedad, EXP-004 (2026-11-14):** corrigiendo solo el nivel con la tasa de golpes de los 10 años previos, MX pasa a Brier 0,02227 y supera a B0 y a MH con intervalos que excluyen cero. Pero la misma corrección sobre el modelo de «golpes previos» rinde casi igual: el mérito es de la tasa base, y no está demostrado que el índice aporte precisión extra. La prueba ya era conocida, así que es evidencia débil. [Informe EXP-004](research/EXP-004-tendencia-temporal.md).

→ [Demo interactiva «El Radiante»](https://svampa-alt.github.io/PsicohistoriaClaude/) · [Informe completo](research/EXP-003-golpes-indice-T.md) · [Resultados JSON](research/EXP-003-results.json)

## Empezar en 2 minutos

```bash
git clone https://github.com/svampa-alt/PsicohistoriaClaude.git
cd PsicohistoriaClaude
python -m unittest discover -s tests     # solo biblioteca estándar, Python 3.9+
python src/exp003_model.py               # reproduce EXP-003 (demo original en docs/exp003.html)
python src/demo_build.py                 # regenera la demo actual (docs/index.html)
```

El panel ya está en `data/exp003_panel.csv`. Para reconstruirlo desde las fuentes (requiere `pyreadr`), ver [el informe](research/EXP-003-golpes-indice-T.md#9-cómo-reproducirlo).

## Cómo participar

- Leé las [reglas de juego](CONTRIBUTING.md): sin fuga de información futura, preespecificado separado de exploratorio, sin datos inventados.
- Elegí una tarea de [research/ISSUES-SUGERIDOS.md](research/ISSUES-SUGERIDOS.md) o de los issues con etiqueta `good first issue`.
- Proponé una [fuente de datos](.github/ISSUE_TEMPLATE/nueva-fuente.md) o un [modelo](.github/ISSUE_TEMPLATE/nuevo-modelo.md) con las plantillas de issue.
- Las metas y el estado verificado están en [HOJA-DE-RUTA.md](HOJA-DE-RUTA.md).

## Objetivo

Explorar, con fines **lúdicos, intelectuales y educativos**, si es posible identificar regularidades estadísticas en la evolución de sociedades humanas y construir modelos matemáticos que describan o anticipen, de forma probabilística y limitada, algunos cambios colectivos.

No pretendemos haber descubierto leyes deterministas de la historia, ni presentar la psicohistoria de ficción como una ciencia establecida. El proyecto es una investigación recreacional abierta a hipótesis refutables, simulaciones, datos históricos, experimentos reproducibles y resultados negativos.

## Principios

- **Curiosidad y rigor:** separar observaciones, supuestos, simulaciones e inferencias.
- **Reproducibilidad:** documentar fuentes, ecuaciones, parámetros, código y resultados.
- **Validación:** contrastar modelos con referencias simples y datos fuera de muestra antes de atribuirles capacidad predictiva.
- **Transparencia:** conservar errores, limitaciones, resultados negativos y correcciones.
- **Persistencia sin duplicación:** un registro canónico por experimento, identificadores estables y actualizaciones trazables mediante commits.
- **Uso responsable:** no utilizar modelos exploratorios como fundamento suficiente para decisiones de alto impacto ni para manipular poblaciones.

## Primer modelo experimental (EXP-001)

Definimos un índice hipotético de tensión colectiva:

```text
T = 0.40 E + 0.35 P + 0.25 I
```

donde E representa tensión económica, P polarización y I fragilidad institucional, normalizadas entre 0 y 1.

Una dinámica inicial de simulación:

```text
T[t+1] = clip(T[t] + alpha*S[t] - beta*R[t], 0, 1)
```

S representa shocks y R capacidad de recuperación. **Los pesos y parámetros son ilustrativos; no han sido estimados ni validados con datos reales.**

Ejemplo simulado: E=0.65, P=0.70, I=0.40 produce T=0.605. Con alpha=0.30, S=0.40, beta=0.20 y R=0.25, el siguiente valor es T=0.675. No constituye una predicción histórica.

## Registro y continuidad

Este repositorio es la fuente de referencia para documentación, datos, experimentos y código. Cada nuevo avance debe revisar el estado existente antes de crear archivos o repetir pruebas. Identificaremos experimentos como `EXP-001`, `EXP-002`, etc., y distinguiremos expresamente **propuesto / implementado / ejecutado / validado**.

El primer avance es conceptual y simulado; la siguiente etapa es operacionalizar variables con datos históricos verificables, definir líneas base y construir pruebas retrospectivas sin fuga de información futura.

## Colaboraciones bienvenidas

**Toda colaboración, fork, propuesta, crítica constructiva o retroalimentación es bienvenida**, siempre que aporte positivamente al proyecto. Nos interesan especialmente las contribuciones que mejoren la calidad de los datos, las formulaciones matemáticas, la reproducibilidad, la validación y la claridad de las conclusiones.

Se puede participar abriendo un *issue*, proponiendo cambios mediante *pull requests*, compartiendo experimentos o creando un *fork* con enfoques alternativos. Las contribuciones se evaluarán por su fundamento y utilidad, no por confirmar nuestras hipótesis.

## Inspiración y alcance

Inspirado en la obra literaria de Isaac Asimov, sin afiliación con sus titulares de derechos. El repositorio no reproduce el texto de las novelas. El proyecto no tiene fines comerciales definidos: su propósito actual es recreacional, intelectual y de aprendizaje colectivo.

## Estado

- EXP-001: formulación matemática inicial y ejemplos simulados; **sin validación empírica**.
- EXP-002: **implementado parcialmente** — lector CSV entidad-año, baselines B0 (tasa histórica global) y B1 (tasa por entidad contraída hacia la global), cálculo Brier y pruebas unitarias; [protocolo de variables y evaluación](research/EXP-002-plan.md). **Sin datos históricos incorporados ni validación empírica**. [Avance 002-B: ecuaciones, pruebas y contraste sintético negativo](research/EXP-002-plan.md#avance-diario-002-b-baseline-por-entidad-2026-11-07). Pruebas automáticas: [ejecución satisfactoria](https://github.com/svampa-alt/Psicohistoria-lab/actions/runs/42207584555).

- EXP-002-C (2026-11-08): puerta de calidad de cobertura explícita en [`src/coverage.py`](src/coverage.py), dos pruebas nuevas y selección documental de COW guerras interestatales v4.0 + membresía estatal como fuentes candidatas. [Protocolo y límites](research/EXP-002-plan.md#avance-diario-002-c-cobertura-explicita-y-seleccion-de-fuente-2026-11-08). **No se descargaron datos reales ni se validaron modelos históricos.**

- EXP-002-D (2026-11-09): [adaptador local COW](src/cow_adapter.py), [pruebas sintéticas](tests/test_cow_adapter.py) y [registro de supuestos y límites](research/EXP-002-plan.md#avance-diario-002-d-adaptador-cow-y-prueba-temporal-sintetica-2026-11-09). **Aún sin datos históricos incorporados, ni validación empírica.**

Los avances futuros deben conservar un historial auditable y evitar duplicar experimentos o repositorios.

- EXP-002-E (2026-11-10): [comparación pareada B0/B1](src/compare_baselines.py), [pruebas sintéticas](tests/test_compare_baselines.py) y [protocolo con bootstrap anual](research/EXP-002-plan.md#avance-diario-002-e-contraste-pareado-reproducible-2026-11-10). **Código implementado; sin datos históricos procesados ni capacidad predictiva validada.** La reconciliación de episodios COW continúa pendiente.

- EXP-002-F (2026-11-10): [ejemplo práctico mínimo y reproducible](research/EXP-002-F-ejemplo-practico.md) con dos entidades sintéticas y corte temporal 2002. Brier B0=0.25, B1=0.0625 con strength=2 **calculados analíticamente**; no son resultados históricos ni validación empírica. No se alteró el modelo EXP-001.

- EXP-002-G (2026-11-10): [descarga reproducible de fuentes oficiales COW](src/cow_official_run.py) y [pruebas del ZIP](tests/test_cow_official_run.py). Genera hashes, audita el panel y ejecuta B0/B1 solo si el adaptador admite los archivos; registra bloqueos. **Aún no se ejecutó sobre datos históricos reales ni existe validación predictiva.** [Protocolo](research/EXP-002-plan.md#avance-002-g--primer-camino-ejecutable-hacia-un-contraste-historico-real-2026-11-10).

- EXP-002-H (2026-11-10): [primer contraste histórico real con COW](research/EXP-002-H-primer-contraste-historico.md): 8.485 Estado-años de prueba (1950–2007), 133 eventos; Brier B0=0,0155789940, B1=0,0155668684. La diferencia es ínfima y su intervalo descriptivo incluye cero; **no se demostró ventaja predictiva robusta**. Los reingresos y episodios secundarios siguen pendientes de auditoría. Se corrigieron los encabezados reales del adaptador.

- EXP-002-I (2026-11-11): [sensibilidad a StartYear2](research/EXP-002-I-sensibilidad-segundos-episodios.md), con [código reproducible](src/cow_second_onset_sensitivity.py) y [resultados JSON](research/EXP-002-I-results.json). Los 19 segundos episodios válidos agregan 5 Estado-años positivos, todos antes de 1950. Test 1950–2007: 8.485 observaciones, 133 eventos; Brier B0=0,0155926964 y B1=0,0155782024 con ambos episodios. **No hay ventaja predictiva robusta demostrada ni validación de EXP-001**. Datos COW originales no incorporados al repositorio.

- EXP-003 (2026-11-11): [índice T frente a golpes de Estado](research/EXP-003-golpes-indice-T.md) — **ejecutado sobre datos reales** (Powell & Thyne, Polity IV, Maddison 2013, V-Dem; 6.848 países-año, 310 eventos). Corte preespecificado 1960–1989 / 1990–2014 (efectivo hasta 2011). Brier B0=0,02370, MH=0,02313, MT=0,02607, MX=0,02446; AUC MT=0,740, MX=0,801. **T discrimina pero no mejora el Brier de B0; solo MH tiene IC que excluye cero.** Variantes expansivas marcadas como exploratorias. [Código](src/exp003_model.py), [panel](data/exp003_panel.csv), [manifiesto con hashes](data/exp003_manifest.json), [pruebas](tests/test_exp003.py), [demo](https://svampa-alt.github.io/PsicohistoriaClaude/). Sin validación causal ni de EXP-001.

- EXP-004 (2026-11-14): [corrección de tasa base](research/EXP-004-tendencia-temporal.md) — **ejecutado**, con [preregistro](research/EXP-004-preregistro.md) previo. MX_c: Brier 0,02227 (+6,0 % vs B0), AUC 0,807; IC vs B0 [−0,00199; −0,00084] y vs MH [−0,00127; −0,00044]. **H3 no cumplida:** MX_c no supera de forma demostrable a MH_c (0,02237). Ventana de prueba ya conocida por EXP-003: evidencia débil, pendiente de confirmar con años nuevos. [Código](src/exp004_tendencia.py), [pruebas](tests/test_exp004.py), [resultados](research/EXP-004-results.json).

- EXP-005 (2026-11-15, en curso): [panel actualizado](research/EXP-005-panel-actualizado.md) con fuentes originales — Powell & Thyne V2026.08.29, Maddison 2023 y Polity5. **8197 países-año, 1960–2019, 327 eventos**; control contra EXP-003: 99,9 % de outcomes iguales. La prueba de confirmación sobre 2012–2019 (14 eventos) está [preregistrada](research/EXP-005-preregistro.md) y **no ejecutada**.
- EXP-005 (2026-11-16): [confirmación preregistrada](research/EXP-005-confirmacion.md) sobre 2012–2019 — **ejecutado**. MX_c Brier 0,01103 (+8,9 % vs B0), AUC 0,805; IC vs B0 [−0,00131; −0,00081], vs MH [−0,00147; −0,00062]. **C3 no confirmada** (MH_c 0,01108). Solo 14 eventos y 8 bloques anuales. [Código](src/exp005_evaluate.py), [resultados](research/EXP-005-results.json).
- EXP-006 (2026-11-17/18): [panel con V-Dem](research/EXP-006-panel-vdem.md) en lugar de Polity, que cubre **1960–2025** (9248 filas, 345 eventos), con polarización continua. La prueba sobre 2020–2025, cuando los golpes volvieron a subir, está [preregistrada](research/EXP-006-preregistro.md) y [**ejecutada**](research/EXP-006-resultados.md): D1 y D3 cumplidas (MX_c Brier 0,01743 vs B0 0,01829 y MH_c 0,01783), D2 no (MH 0,01792). Subestima la ola de 2021.
- EXP-007 (2026-11-19): [¿aportan las interacciones?](research/EXP-007-interacciones.md) — **ejecutado** con [preregistro](research/EXP-007-preregistro.md). **Resultado negativo:** en 1990–2025 (109 eventos) quitar E×I y P×I **mejora** el Brier (Δ +0,00018 a favor del modelo sin interacciones, IC [+0,00003; +0,00033]) y no cambia el AUC. El modelo más simple, MXs_c, es el mejor hasta ahora. [Código](src/exp007_interacciones.py), [resultados](research/EXP-007-results.json).
- EXP-008 (2026-11-20): [disolución de la URSS y casos comparables](research/EXP-008-urss-1991.md) — **ejecutado** con [preregistro](research/EXP-008-preregistro.md). Con datos de 1990, la URSS estaba en el percentil 79 del índice T (puesto 32 de 147): tensa, pero no distinguible de otros 31 Estados que no se disolvieron. Yugoslavia, percentil 91; Checoslovaquia (separación pacífica), 48. **El índice no anticipa disoluciones** (permutación p = 0,089, solo 3 casos). [Código](src/exp008_disoluciones.py).
- EXP-009 (2026-11-21): [recalibración rápida del nivel](research/EXP-009-recalibracion.md) — **ejecutado** con [preregistro](research/EXP-009-preregistro.md). Reajustar el intercepto con los errores de los últimos 5 años **empata** con la corrección por tasa global en 1990–2025 (K1 no cumplida; Brier 0,01875 en ambos), pero se adapta mejor a la ola reciente: en 2020–2025 la brecha de nivel baja de 0,94 a 0,42 puntos (K3). Ninguno anticipa el salto de 2021. [Código](src/exp009_recalibracion.py).
- EXP-010 (2026-11-22/23): [población y urbanización](research/EXP-010-resultados.md) del Banco Mundial — **ejecutado** con [preregistro](research/EXP-010-preregistro.md). **Resultado negativo:** no mejoran el Brier (G1, IC [−0,00004; +0,00017]) y **empeoran** el orden de riesgo (AUC −0,014, IC [−0,025; −0,003]). La urbanización duplica la información del PIB. El mejor modelo sigue siendo MXs_c.
- EXP-011 (2026-11-24/25): [poder militar y movilización masiva](research/EXP-011-resultados.md) de V-Dem — **ejecutado** con [preregistro](research/EXP-011-preregistro.md). **Primer resultado positivo al agregar información:** el modelo con estas variables ordena mejor el riesgo (AUC 0,845 contra 0,818; Δ +0,027, IC [+0,015; +0,039]). El Brier mejora pero sin significación (M1). Casi todo el aporte viene del poder militar en el ejecutivo.
- EXP-012 (2026-11-26, en curso): [nueva familia de eventos](research/EXP-012-panel-caidas.md) — caídas de gobernantes por protesta popular o rebelión (Archigos): 47 episodios individuales en el panel, entre ellos Irán 1979, Filipinas 1986 y Rumania 1989. Prueba [preregistrada](research/EXP-012-preregistro.md) y [**ejecutada**](research/EXP-012-resultados.md): el modelo ordena el riesgo fuera de muestra (AUC 0,762, R3) pero no mejora el Brier (R1 y R2 no cumplidas) y **no vio la Primavera Árabe** (Egipto 2011 en el puesto 107 de 158).
- Licencias (2026-11-28): [inventario](research/LICENCIAS-FUENTES.md). Maddison 2023 es CC BY 4.0; Polity5 prohíbe redistribuir sin permiso, y algunos paneles de EXP-003 y EXP-005 publican valores de polity2: **pendiente de decisión**.
- EXP-013 (2026-11-29): [modelo congelado](research/EXP-013-modelo-congelado.md) para una prueba prospectiva limpia, sin pronósticos: E, P, I, PIB, golpes previos, poder militar y movilización, con recalibración rápida del nivel. Desempeño histórico (**exploratorio**): Brier 0,01854 y AUC 0,850 en 1990–2025. Se evaluará con 2026 cuando se publiquen los datos.
- Demo (2026-11-29): [«El Radiante»](https://svampa-alt.github.io/PsicohistoriaClaude/) actualizada al modelo actual (MXm_c, V-Dem) con evaluación histórica 1990–2025 y una bitácora de EXP-003 a EXP-013. La demo original de EXP-003 sigue en `docs/exp003.html`. Sin pronósticos a futuro.
- EXP-014 (2026-11-30): [ranking de riesgo de golpe 2026](research/EXP-014-ranking-2026.md) con el modelo congelado, **juego estadístico, no predicción**. Publicado con hash antes de que se cierren los datos de 2026; se evaluará cuando Powell & Thyne publique el año completo. Próximo: modelo con datos de dos años atrás para poder ensayar 2027.
- EXP-015 (2026-12-01): [modelo con rezago de dos años](research/EXP-015-resultados.md) — **ejecutado** con [preregistro](research/EXP-015-preregistro.md). Supera a la tasa histórica y a los golpes previos con el mismo horizonte (L1 y L2 cumplidas; Brier 0,01902, AUC 0,833). Mirar un año más atrás cuesta algo de precisión (AUC −0,018). Por la regla preregistrada, corresponde congelarlo y publicar un ranking para 2027.
- EXP-016 (2026-12-02): [ranking de riesgo de golpe 2027](research/EXP-016-ranking-2027.md) con el modelo de rezago 2 congelado (hash publicado), **juego estadístico, no predicción**. Datos hasta 2025. Se evaluará cuando haya datos de 2027.
- Demo (2026-12-03): se agregó la sección «Rankings congelados» con los 15 primeros de 2026 (EXP-014) y 2027 (EXP-016), leídos tal cual se publicaron, con fecha, hash y el aviso de juego estadístico.
- EXP-017 (2026-12-04): [baselines congelados y evaluador](research/EXP-017-evaluacion-prospectiva.md) de los rankings 2026 y 2027 — las probabilidades de referencia (tasa histórica y golpes previos) quedan fijadas hoy con hash; evaluador implementado, **no ejecutado** hasta que haya datos.
- Demo (2026-12-05): gráfico de la tasa anual de golpes 1960–2025 contra la probabilidad media predicha por B0, MH y el modelo actual desde 1990 (issue #2).
- Demo (2026-12-06): selector de idioma español/inglés (issue #6); recuerda la elección y detecta el idioma del navegador. Los nombres de país siguen como en la fuente original (en inglés).
- Demo (2026-12-07): en español los nombres de país se muestran traducidos (tabla CLDR a partir del código COW, con correcciones para Estados históricos; [data/nombres_paises_es.json](data/nombres_paises_es.json)). Cierra el issue #6.
- Datos (2026-12-12): [UCDP v26.1](research/FUENTE-UCDP.md) (conflictos armados 1946–2025, CC BY 4.0) descargado y verificado con hash; Powell & Thyne V2026.08.29 confirmado idéntico a la versión oficial vigente.
- EXP-018 (2026-12-13/14): [conflicto armado (UCDP) como predictor de golpes](research/EXP-018-resultados.md) — **ejecutado** con [preregistro](research/EXP-018-preregistro.md). **Negativo:** el conflicto duplica la tasa bruta de golpes (6,3 % contra 3,2 %), pero no mejora al modelo actual ni en Brier ni en AUC (K1 y K2 no cumplidas). Esa información ya la capturan el poder militar, la fragilidad y los golpes previos.
- EXP-019 (2026-12-15/16): [inicio de conflicto armado interno](research/EXP-019-resultados.md) (UCDP) como familia de eventos — **ejecutado** con [preregistro](research/EXP-019-preregistro.md). **Negativo en las tres hipótesis:** con las variables de golpes, el modelo ordena algo el riesgo (AUC 0,673, por debajo del umbral de 0,70) pero no le gana a la tasa histórica. Anticipar guerras civiles requeriría un modelo propio.
- Datos (2026-12-17): [COW National Material Capabilities v7](research/FUENTE-COW-NMC.md) (gasto y personal militar 1816–2022) descargado con hash. Sus condiciones prohíben redistribuir sin permiso, así que solo se publicarán resultados agregados. Powell & Thyne sin versión nueva (sigue la del 29/08/2026).
- EXP-020 (2026-12-18/19): [peso material de los militares (COW NMC)](research/EXP-020-resultados.md) — **ejecutado** con [preregistro](research/EXP-020-preregistro.md). **Negativo:** gasto y personal militar por habitante no mejoran a MXm_c (N1 y N2 no cumplidas; AUC 0,849 contra 0,850). Exploratorio: sin la medida institucional de V-Dem el AUC cae a 0,823; importa que los militares estén en el gobierno, no cuánto se gasta en ellos.
- EXP-021 (2026-12-20): [calibración del modelo congelado](research/EXP-021-calibracion.md) — **descriptivo**, sin modelos nuevos. En 1990–2025 el modelo congelado predice 130 golpes contra 109 observados (O/E 0,84, IC [0,68; 1,01]) y el quintil de mayor riesgo está bien calibrado (7,5 % contra 7,2 %). Sin corrección de nivel se sobreestima unas 3 veces. En 2020–2025, con la ola del Sahel, pasa a subestimar (O/E 1,23, IC [0,73; 2,13]).
- EXP-022 (2026-12-27): [inflación (Banco Mundial) como predictor de golpes](research/EXP-022-resultados.md) — **ejecutado** con [preregistro](research/EXP-022-preregistro.md) previo a la descarga. **Negativo:** I1 e I2 no cumplidas (Brier 0,01852 contra 0,01854; AUC 0,844 contra 0,845). La inflación alta va con más golpes en bruto, pero el modelo ya captura esa fragilidad. Powell & Thyne sin versión nueva (verificado en jonathanmpowell.com).
- EXP-023 (2026-12-31): [nivel adaptativo con memoria ponderada](research/EXP-023-resultados.md) (issue #4), **ejecutado** con [preregistro](research/EXP-023-preregistro.md). **A1 no cumplida:** en 2020–2025, el total queda más parejo (O/E 1,09 contra 1,23 del congelado), pero la brecha año por año no baja (0,83 contra 0,78 puntos): reacciona antes a la ola de 2021 y se pasa en 2022. Empata con el congelado en 1990–2025 (Brier 0,01853 contra 0,01854).
