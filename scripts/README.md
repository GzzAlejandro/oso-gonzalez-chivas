# Carpeta `scripts/` — Pipeline de Datos, Estadística y Visualización

Reúne los **17 scripts** del proyecto (Python y PowerShell), numerados en el orden lógico de ejecución desde la extracción hasta las láminas finales y la sincronización con Power BI.

## 1. Extracción de datos
- **`01_extract_chivas.py`** — Descarga partidos y alineaciones de Chivas en Liga MX (FotMob + respaldo ESPN `espn_723396`).
- **`02_extract_ligamx.py`** — Extrae métricas por torneo de mediocentros DM/CM calificados en toda la Liga MX.
- **`05_extract_spatial_fotmob.py`** — Descarga coordenadas de toques (`heatmaps`) y eventos de tiro (`Zona 14` y `xG`).

## 2. ETL, pruebas estadísticas y scouting
- **`03_etl_star_schema.py`** — Limpia, valida y genera la base SQLite local y las tablas principales del esquema estrella.
- **`04_eda_hipotesis_ancla.py`** — Corre pruebas no paramétricas Mann-Whitney U, Hedges' *g* y corrección Benjamini-Hochberg (FDR).
- **`06_spatial_and_benchmark_viz.py`** — Calcula tablas espaciales de centroide, dispersión `1σ` y tasas `/90` en Zona 14 (`ON` vs `OFF`).
- **`07_build_scout_and_similitud.py`** — Construye la ficha del Oso, matriz de similitud coseno/euclidiana y auditoría de cantera.
- **`11_build_radar_table.py`** — Genera la tabla larga de 8 ejes para comparativas de radar en Liga MX.
- **`12_build_ligamx_duplas.py`** — Evalúa dobles pivotes en los `19` clubes de Liga MX (Era Milito).
- **`13_build_panel3_shortlist.py`** — Consolida el shortlist de `11` relevos mexicanos y los 8 ejes H2H del Panel 3.

## 3. Visualización profesional y recursos de cancha
- **`14_generate_club_dossier_charts.py`** — Produce la portada/sello PNG editoriales (`docs/assets/`) y las **5 láminas a `300 DPI`** (`docs/figures/`) usando `mplsoccer`, `matplotlib`, `adjustText` y `highlight_text`.
- **`09_generate_pitch_backgrounds.py`** — Dibuja fondos de cancha calibrados `105×68 m` para Power BI.
- **`10_generate_synoptic_pitches.py`** — Construye grillas SVG (15/18/54 zonas) y TopoJSON para *Synoptic Panel* y *Shape Map*.

## 4. Power BI y automatización local
- **`08_generate_pbip_project.py`** — Generador base de la estructura `.pbip` / TMDL del tablero.
- **`powerbi_mcp_server.py`** — Servidor MCP local para consultar e inspeccionar Power BI Desktop vía Tabular/ADOMD.
- **`sync_panel2_live.ps1`** — Script PowerShell para sincronizar visuales y medidas del Panel 2 en vivo.
- **`sync_panel3_live.ps1`** — Script PowerShell para sincronizar el Panel 3 y fragmentos de imagen locales.
