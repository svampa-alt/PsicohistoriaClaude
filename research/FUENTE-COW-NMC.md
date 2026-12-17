# COW — National Material Capabilities v7 (paso de datos)

Fecha: 2026-12-12 a 2026-12-17 · Estado: **descargado y verificado; todavía no se usa en ningún modelo**.

| Archivo | Versión | Cobertura | SHA-256 |
|---|---|---|---|
| `NMCv7.zip` (contiene `NMC-v7-abridged.zip` → `NMC-70-abridged.csv`) | 7.0 (columna `version` = 2025) | 1816–2022, 17.121 países-año | `07b7396cbf0a06a3a57d97dfb56e316c5720b6feeab06db4578bcb6447be51a9` |

URL: https://correlatesofwar.org/wp-content/uploads/NMCv7.zip (anunciada en https://correlatesofwar.org/news/nmc-data-v7-available-new-data-host/).

Variables: gasto militar (`milex`), personal militar (`milper`), producción de hierro y acero (`irst`), consumo de energía (`pec`), población total y urbana (`tpop`, `upop`) y el índice compuesto de capacidad (`cinc`). Código de país COW (`ccode`), el mismo que usa el panel.

## Condiciones de uso (leídas en correlatesofwar.org/data-sets, 2026-12-17)

- Los datos **no** pueden usarse para ninguna actividad comercial.
- Cada dataset debe citarse como indica su página.
- Redistribuir, publicar o diseminar los datos requiere **permiso escrito** del director de COW y del responsable del dataset.

En consecuencia, igual que con Polity: los valores crudos **no** se suben al repositorio (quedan en `_fuentes/cow/`). Tampoco se publican paneles con columnas de NMC país por país, solo resultados agregados de modelos. Se registra en [LICENCIAS-FUENTES.md](LICENCIAS-FUENTES.md).

## Uso previsto (a preregistrar)

El gasto y el personal militar per cápita como medidas **materiales** del peso de los militares, para contrastar con la medida **institucional** de V-Dem (`v2x_ex_military`), que fue la única variable que mejoró el modelo (EXP-011). Cobertura hasta 2022: alcanza para evaluar hasta 2023.

## Cita

Singer, J. D., Bremer, S. y Stuckey, J. (1972). *Capability Distribution, Uncertainty, and Major Power War, 1820-1965*. En B. Russett (ed.), *Peace, War, and Numbers*. Beverly Hills: Sage, 19–48. Versión 7.0 del dataset (cita exacta de la v7: **no verificada**, pendiente de la documentación incluida en el zip).
