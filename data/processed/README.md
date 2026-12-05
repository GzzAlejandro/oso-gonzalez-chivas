# Carpeta `data/processed/` — Tablas Limpias (20 CSVs)

Contiene las **20 tablas en formato CSV (UTF-8-SIG)** ya limpias, normalizadas por 90 minutos y listas tanto para análisis en Python como para el modelo semántico de Power BI.

## Inventario de archivos y conteos verificados

### Dimensiones (`dim_*`)

| Archivo | Filas | Qué describe | Uso principal |
| :--- | :---: | :--- | :--- |
| `dim_calendario.csv` | `870` | Fechas diarias continuas (`2024-07-06` a `2026-11-22`). | Eje temporal en Power BI |
| `dim_competencias.csv` | `5` | Los 5 torneos de Liga MX (`LMX_AP24` a `LMX_AP26`). | Segmentación por torneo |
| `dim_oso_scout_card.csv` | `1` | Ficha biográfica y KPIs resumen del `#28` (sin retratos Base64). | Panel 1 Power BI |

### Tablas de hechos (`fact_*`)

| Archivo | Filas | Qué describe | Uso principal |
| :--- | :---: | :--- | :--- |
| `fact_chivas_partidos.csv` | `92` | Los `92` partidos de Chivas (`35` Pre-Milito · `57` Era Milito) con estatus del Oso, `xG`, `xGA` y `PPP`. | Paneles 1, 2 y 3 / ETL |
| `fact_oso_match_logs.csv` | `78` | Partidos de Liga MX en los que jugó Fernando González. | Panel 1 Power BI |
| `fact_chivas_mediocentros_logs.csv` | `479` | Rendimiento partido a partido de los mediocentros de Chivas. | Pruebas Intra-Chivas / Panel 2 |
| `fact_ligamx_mediocentros.csv` | `315` | Mediocentros calificados por torneo en Liga MX (`>= 450` min). | Agregación de benchmarking |
| `fact_mediocentros_heatmap_coords.csv` | `14,380` | Coordenadas reales `(x, y)` de toques en cancha `105×68 m`. | Lámina 01 (Python) / Panel 2 |
| `fact_chivas_tiros_espacial.csv` | `2,348` | Tiros propios y concedidos con `xG` y bandera de `Zona 14`. | Lámina 02 (Python) / Panel 2 |
| `fact_radar_mediocentros.csv` | `1,920` | Tabla larga de 8 ejes por mediocentro y alcance Liga MX. | Radar del Panel 1 |
| `fact_scouting_jovenes_chivas.csv` | `12` | Seguimiento interno de jóvenes y canteranos (`<= 25` años). | Auditoría de cantera |
| `fact_panel3_radar_11.csv` | `102` | Ejes de radar H2H para Oso, Mediana Top 50 y 11 candidatos mexicanos. | Lámina 03 (Python) / Panel 3 |

### Agregados y benchmarking (`agg_*`)

| Archivo | Filas | Qué describe | Uso principal |
| :--- | :---: | :--- | :--- |
| `agg_ligamx_top_mediocentros.csv` | `234` | Ranking ponderado Liga MX (`77` calificados en Era Milito `>= 900'`). | Lámina 04 (Python) / Benchmarking |
| `agg_ligamx_duplas_mediocentros.csv` | `56` | Comparativa de dobles pivotes de los `19` clubes de Liga MX. | Lámina 04 (Python) / Panel 2 |
| `agg_scouting_similitud_oso.csv` | `77` | Distancia euclidiana/similitud frente al Oso entre los `77` de Liga MX. | Selección de relevos |
| `agg_panel3_shortlist_11.csv` | `12` | Shortlist ejecutiva: Oso base + `11` candidatos mexicanos (LMX y Cantera). | Lámina 05 (Python) / Panel 3 |

### Tablas estadísticas y espaciales (`eda_*`)

| Archivo | Filas | Qué describe | Uso principal |
| :--- | :---: | :--- | :--- |
| `eda_statistical_tests.csv` | `36` | Pruebas Mann-Whitney U, tamaño de efecto Hedges' *g* y ajuste FDR. | Validación estadística |
| `eda_oso_diagnostico_top50.csv` | `28` | Desglose de métricas del Oso frente a la mediana Top 50 Liga MX. | Diagnóstico de perfil |
| `eda_huella_espacial_mediocentros.csv` | `10` | Centroide `(x̄, ȳ)`, dispersión `1σ` y `% Zona Ancla` por mediocentro. | Lámina 01 (Python) |
| `eda_blindaje_zona14_on_off.csv` | `6` | Tasas `/90` de tiros y `xGA` en Zona 14 con Oso `ON` vs. `OFF`. | Lámina 02 (Python) |
