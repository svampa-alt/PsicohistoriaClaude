# Licencias de las fuentes de datos

Verificación del 2026-11-28. **Verificada** = se leyó el texto de la licencia en el sitio del titular durante esa fecha. **No verificada** = la red de la sesión bloquea el sitio o no se encontró el texto.

| Fuente | Uso en el laboratorio | Licencia | Estado | ¿Se puede redistribuir? |
|---|---|---|---|---|
| Maddison Project Database 2023 | PIB per cápita (EXP-005 en adelante) | **CC BY 4.0**, declarada en dataverse.nl (doi:10.34894/INZBF2, versión 1, 2024-04-26) | **Verificada** | Sí, citando la fuente |
| Polity5 / Polity IV (Center for Systemic Peace) | Universo de Estados; polity2 y polcomp en EXP-003 y EXP-005 | Copyright CSP: «Reproduction or redistribution of these resources, or substantial portions thereof, is prohibited without prior, written permission» (systemicpeace.org/inscrdata.html) | **Verificada** | **No**, sin permiso escrito del CSP |
| V-Dem v16 (paquete `vdemdata`) | Polarización, poliarquía, poder militar, movilización (EXP-006 en adelante) | El paquete declara GPL-3; la licencia propia de los datos está en v-dem.net, que está bloqueado | No verificada | No verificado |
| Powell & Thyne, golpes | Variable de resultado | No se encontró texto de licencia; la redistribución en `data/fuentes/` la aprobó el usuario el 2026-11-15 | No verificada | Aprobado por el usuario |
| UCDP (Uppsala Conflict Data Program), v26.1 | Conflictos armados (incorporado el 2026-12-12) | **CC BY 4.0**, declarada en ucdp.uu.se/downloads | **Verificada** | Sí, citando las publicaciones de cada dataset |
| COW National Material Capabilities v7 | Gasto y personal militar (incorporado el 2026-12-17) | Uso no comercial; redistribución solo con permiso escrito del director de COW (correlatesofwar.org/data-sets) | **Verificada** | **No**: los valores no se publican país por país |
| Archigos (vía AuthoritarianismBook) | Caídas de gobernantes (EXP-012) | Sitio de los autores bloqueado | No verificada | No verificado |
| Banco Mundial (API WDI) | PIB 2023–2024, población, urbanización | Sitios de términos bloqueados | No verificada | No verificado |
| AuthoritarianismBook (X. Márquez) | Intermediario de EXP-003 y EXP-012 | GPL-3 (DESCRIPTION del paquete) | Verificada (paquete) | El paquete sí; los datos de terceros que contiene dependen de cada fuente |

## Problema detectado: valores de Polity publicados en el repositorio

Estos archivos públicos contienen valores de polity2 (o variables directamente derivadas) país por país:

- `data/exp003_panel.csv`: `polity2_lag`, `factional_lag`, y además I y T, que se calculan a partir de polity2.
- `data/exp005_panel.csv`: `polity2_lag`, `factional_lag`, I y T.
- `data/EXP-002-K-political-panel-1980-1990.csv`, incorporado por el usuario desde Psicohistoria-lab: `polity2_lag1` y `polity_x_logdur_lag1`, para un subconjunto pequeño de países.

Según el texto del CSP, publicar esas columnas para todos los países-año podría constituir redistribución de una «porción sustancial» sin permiso. Los paneles desde EXP-006 en adelante **no** contienen valores de Polity: solo usan la lista de Estados.

**No se borró nada.** Afecta archivos ya publicados, la reproducibilidad de EXP-003 y EXP-005, y el historial de git, así que es una decisión del dueño del repositorio. Opciones:

1. **Recomendada:** quitar las columnas de Polity (y las derivadas I y T) de los CSV públicos y dejar el script que las reconstruye localmente desde las fuentes originales, como se hace con Maddison. Los resultados publicados no cambian. El historial de git conserva las versiones viejas; borrarlas del historial requeriría reescribirlo.
2. Pedir permiso escrito al Center for Systemic Peace.
3. Dejarlo como está, asumiendo el riesgo.

## Seguimiento

- **2026-11-29:** el usuario eligió la opción 2 y envió el pedido de permiso escrito a contact@systemicpeace.org, la dirección de la página de contacto del CSP. Mientras la respuesta esté pendiente, los archivos quedan como están y no se agregan valores nuevos de Polity a archivos públicos. La corrida diaria revisa si llegó respuesta y la informa; no actúa sola.
- **2026-12-12:** procedencia de Powell & Thyne V2026.08.29 confirmada en el sitio de los autores (mismo hash). Sigue sin texto de licencia explícito.
