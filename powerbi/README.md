# Carpeta `powerbi/` — Proyecto Power BI (`.pbip` + TMDL)

Contiene el reporte interactivo de **3 paneles** en formato desarrollador de Power BI (`PBIP`), con el modelo semántico versionado en texto legible (**TMDL**) y los temas visuales JSON en paleta Chivas.

## Contenido principal

- **`oso_milito_report.pbip`** — Archivo de entrada para abrir en Power BI Desktop.
- **`oso_milito_report.Report/`** — Definición de las 3 páginas visuales (`01 · Scout Oso González`, `02 · Impacto Colectivo & Doble Pivote`, `03 · Benchmarking Liga MX & Relevos`).
- **`oso_milito_report.SemanticModel/`** — Modelo estrella en TMDL con **`119` medidas DAX** en `_Medidas_DAX.tmdl` y parámetro `DataFolderPath` en `expressions.tmdl`.
- **`chivas_paleta_pura.json`**, **`chivas_powerbi_theme.json`**, **`chivas_powerbi_theme_claro.json`** — Temas JSON corporativos para tarjetas y visuales.

## Cómo abrirlo en 3 pasos

1. Haz doble clic en `oso_milito_report.pbip` (Power BI Desktop versión actualizada con soporte PBIP/TMDL).
2. Ve a **Inicio -> Transformar datos -> Editar parámetros** y cambia **`DataFolderPath`** hacia tu carpeta local `.../01-osogonzalez/data/processed/`.
3. Presiona **Actualizar** para cargar los 20 CSVs. Si trabajas en Windows y deseas sincronizar retratos locales en el Panel 3, ejecuta `scripts/sync_panel3_live.ps1` con el reporte abierto.

> Consulta el diccionario completo de tablas y medidas en [`docs/dax_measures.md`](../docs/dax_measures.md).
