# UCDP — incorporación (paso de datos)

Fecha: 2026-12-12 · Estado: **descargado y verificado; todavía no se usa en ningún modelo**.

Fuente nueva tras habilitar la red el 2026-12-11. Licencia **CC BY 4.0**, verificada en la página de descargas. Los archivos crudos quedan en `_fuentes/ucdp/`, que no se sube al repositorio.

| Archivo | Versión | Cobertura | SHA-256 |
|---|---|---|---|
| `ucdp-prio-acd-261-csv.zip` (UCDP/PRIO Armed Conflict Dataset) | 26.1 | 1946–2025, 2.816 conflictos-año | `5f951743222964674a446e32a5a871077b29bd13349588d85fc59953d89c878a` |
| `ucdp-intrastate-country-onset-251.csv` (UCDP Onset, conflicto interno por país) | 25.1 | 1946–2024, 12.553 países-año | `e2b59e65aaca88403991465b78fb407d7eddcefadeb18c7f1397bfe2ea83fe6a` |

URLs:

- https://ucdp.uu.se/downloads/ucdpprio/ucdp-prio-acd-261-csv.zip
- https://ucdp.uu.se/downloads/onset/ucdp-intrastate-country-onset-251.csv

Los códigos de país son Gleditsch-Ward (`gwno_loc`, `gwno_a`), los mismos que se tradujeron a COW en EXP-012.

## Usos previstos (a preregistrar antes de mirar resultados)

1. **Variable nueva para golpes:** conflicto armado en curso en el país en t−1 (y su intensidad). La guerra civil es un predictor clásico de golpes.
2. **Familia de eventos nueva:** inicio de conflicto armado interno (`onset`), con el mismo diseño de evaluación que los golpes.

## Citas requeridas

- Davies, S., Pettersson, T. y Öberg, M. (2025). *Organized violence 1989–2024, and the challenges of identifying civilian victims*. Journal of Peace Research (o la cita vigente de la versión 26.1, según el codebook).
- Gleditsch, N. P. y otros (2002). *Armed Conflict 1946–2001: A New Dataset*. Journal of Peace Research 39(5).

Las citas exactas de la versión 26.1 se tomarán del codebook (`ucdp-prio-acd-261.pdf`) en el próximo paso. Por ahora quedan **no verificadas**.
