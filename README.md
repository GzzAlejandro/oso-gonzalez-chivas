# El Ancla de Milito: Impacto Táctico y Estadístico de Fernando "Oso" González en Chivas

Pipeline de ingeniería de datos, estadística no paramétrica, análisis espacial y modelado en Power BI (`.pbip`) para medir el papel de Fernando "Oso" González en el Club Deportivo Guadalajara. El alcance actual cubre exclusivamente **Liga MX** a lo largo de **92 partidos oficiales** entre Apertura 2024 y Apertura 2026 (`2024-07-06` a `2026-11-22`).

---

## Inicio Rápido

1. Clona el repositorio y crea un entorno virtual de Python 3.11+:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

2. Si deseas regenerar las tablas procesadas desde los endpoints públicos (sin depender de `data/raw/` local):

```bash
python scripts/01_extract_chivas.py
python scripts/02_extract_ligamx.py
python scripts/03_etl_star_schema.py
python scripts/04_eda_hipotesis_ancla.py
python scripts/05_extract_spatial_fotmob.py
python scripts/06_spatial_and_benchmark_viz.py
python scripts/07_build_scout_and_similitud.py
python scripts/09_generate_pitch_backgrounds.py
python scripts/10_generate_synoptic_pitches.py
python scripts/11_build_radar_table.py
python scripts/12_build_ligamx_duplas.py
```

3. Para abrir el reporte en Power BI Desktop (`powerbi/oso_milito_report.pbip`), ajusta primero la ruta de `File.Contents(...)` en los 12 archivos `.tmdl` de `powerbi/oso_milito_report.SemanticModel/definition/tables/` hacia tu carpeta local `data/processed/`.

---

## Hallazgos Verificados en los Datos

Los resultados corresponden a los cinco torneos incluidos en `data/processed/dim_competencias.csv`: `LMX_AP24` (18 PJ), `LMX_CL25` (17 PJ), `LMX_AP25` (19 PJ), `LMX_CL26` (21 PJ) y `LMX_AP26` (17 PJ).

| Área | Cifras verificadas (`data/processed/`) |
| :--- | :--- |
| **Cambio entre etapas** | **Pre-Milito (Ap24-Cl25, 35 PJ):** `1.31` PPP, `1.23` GF/p, `1.09` GC/p, `34.3%` porterías a cero (`1.01` xGA/p en 34 PJ con xG).<br>**Era Milito (Ap25-Ap26, 57 PJ):** `1.81` PPP, `1.70` GF/p, `1.12` GC/p, `36.8%` porterías a cero (`1.06` xGA/p). |
| **Impacto On/Off (Era Milito)** | Con Oso **Titular (42 PJ):** `1.76` PPP y `1.05` xGA/p (`1.12` GC/p). Con Oso **Ausente (10 PJ):** `1.40` PPP y `1.20` xGA/p (`1.30` GC/p). Como **Suplente (5 PJ):** `3.00` PPP y `0.79` xGA/p. |
| **Doble pivote Oso + Omar Govea** | En Era Milito disputaron `30` PJ juntos como titulares con `1.87` PPP. En las pruebas Mann-Whitney U con ajuste FDR (`eda_statistical_tests.csv`), Oso supera a Govea en `Acciones Defensivas/90` (`5.89` vs `3.57`, $p_{\text{FDR}} < 0.001$, $g = 0.99$) y `Tkl+Int/90` (`3.91` vs `2.47`, $p_{\text{FDR}} = 0.0025$), mientras Govea lidera en `% Precisión de Pase` (`89.96%` vs `85.48%`, $p_{\text{FDR}} = 0.0025$). |
| **Duplas de Liga MX** | En `agg_ligamx_duplas_mediocentros.csv` (19 clubes en Era Milito, `6,923` min combinados), Chivas (`Oso + Govea`) ocupa el puesto **#3 en Índice Ancla (`62.5`)** y el **#1 en pases precisos/90 (`106.5`, `88.9%` precisión)**. |
| **Blindaje de Zona 14** | En Liga MX (`Ap24-Ap26`), Chivas recibe `3.76` tiros/90 en Zona 14 con Oso en cancha (`5,697` min) frente a `4.51` tiros/90 sin él (`2,493` min), una reducción de `-16.6%` (`eda_blindaje_zona14_on_off.csv`). |
| **Perfil individual (Era Milito)** | `47` PJ (`3,648` min), **Índice Ancla `66.4`** (rank `#14` en Era Milito; `#11` global con `68.4`). Fortalezas: `Pases Precisos/90` (`51.26`, P89.6), `Entradas/90` (`2.32`, P86.4), `Intercepciones/90` (`1.38`, P85.7). Puntos débiles: `% Pase Largo` (`47.0%`, P7.8) y `Regates/90` (`0.14`, P12.3). |

---

## Arquitectura del Dashboard Power BI (3 Paneles)

El modelo semántico en TMDL (`powerbi/oso_milito_report.SemanticModel/`) integra 15 tablas (12 importadas desde CSV y 3 calculadas en DAX) y `101` medidas definidas en `_Medidas_DAX.tmdl`.

| Panel | Página en `.pbip` | Estado | Contenido |
| :--- | :--- | :--- | :--- |
| **Panel 1** | `01 · Scout Oso González` (`ReportSectionScoutOso`) | **Completado** (`11` visuales) | Tarjeta Scout con SVG nativo, comparativa contra la mediana del Top 50 Liga MX (`eda_oso_diagnostico_top50`), radar de 8 ejes (`fact_radar_mediocentros`) y lista de fortalezas y puntos débiles. |
| **Panel 2** | `02 · Impacto Colectivo & Doble Pivote` (`e6486ea6bb54343eda8d`) | **Completado** (`13` visuales) | Cortes Pre-Milito vs. Era Milito y On/Off, rendimiento por pareja en mediocampo, blindaje de Zona 14 (`fact_chivas_tiros_espacial`), mapa de calor `105x68 m` (`14,380` toques en `fact_mediocentros_heatmap_coords`) y comparativa de duplas de los 19 clubes (`agg_ligamx_duplas_mediocentros`). |
| **Panel 3** | `03 · Benchmarking Liga MX & Relevos` (`ReportSectionLigaMX`) | **En construcción / Scouting** (`0` visuales en lienzo) | Página creada en `.pbip` lista para recibir visuales sobre tablas ya procesadas en `data/processed/`: Top 77 Liga MX (`agg_ligamx_top_mediocentros`), similitud euclidiana al Oso con filtro mexicano y Sub-23 (`agg_scouting_similitud_oso`) y auditoría de 12 jóvenes/canteranos de Chivas (`fact_scouting_jovenes_chivas`). |

---

## Qué se Publica en GitHub vs. Qué Permanece Solo en Local

Para proteger la privacidad del entorno local, cumplir con derechos de imagen/marcas y mantener el repositorio ligero, el `.gitignore` separa explícitamente los archivos publicables de los recursos que viven únicamente en la computadora del autor:

| Categoría | En GitHub | Solo en local | Detalle |
| :--- | :---: | :---: | :--- |
| Código fuente (`scripts/`), temas `.json`, `.pbip` y TMDL | Sí | Sí | Incluye scripts `01` a `12`, `powerbi_mcp_server.py`, `sync_panel2_live.ps1` y definición del reporte. |
| Tablas analíticas (`data/processed/*.csv`) | Sí | Sí | 18 archivos CSV en `UTF-8-SIG` necesarios para reproducir el modelo. |
| Diagramas geométricos propios (`docs/assets/cancha_*` y `docs/figures/*.svg`) | Sí | Sí | Fondos de cancha `105x68 m`, grillas Synoptic, TopoJSON y 3 figuras SVG analíticas. |
| Retratos, escudos y recursos multimedia de Power BI | **No** | **Sí** | Excluidos en `.gitignore` por decisión del usuario: `docs/assets/candidatos/`, `docs/assets/chivas_7807.png`, `docs/assets/oso_430764.png` y cualquier `.png`/`.jpg`/`.jpeg` dentro de `powerbi/oso_milito_report.Report/StaticResources/RegisteredResources/`. |
| Datos crudos, SQLite y copias duplicadas | **No** | **Sí** | Excluidos: `data/raw/*` (excepto `.gitkeep`), `data/*.db*`, `powerbi/csv_para_powerbi/`, `**/.pbi/localSettings.json` (blobs DPAPI) y `scripts/__pycache__/`. |

Nota al clonar: al abrir `powerbi/oso_milito_report.pbip` fuera de la máquina original, los visuales que dependen de imágenes en `RegisteredResources/` mostrarán recursos faltantes hasta que asignes tus propias imágenes o los sustituyas por formas nativas.

---

## Estructura del Repositorio

```text
01-osogonzalez/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── data/
│   ├── raw/.gitkeep
│   └── processed/                          # 18 tablas CSV del Star Schema y análisis
├── docs/
│   ├── SCOUTING_SCRAPER_PROTOCOL.md        # Protocolo de scouting y normalización /90
│   ├── dax_measures.md                     # Catálogo del modelo semántico y guía MCP
│   ├── assets/                             # Solo plantillas de cancha SVG/PNG y TopoJSON
│   └── figures/                            # 3 gráficas SVG generadas por script 06
├── powerbi/
│   ├── chivas_paleta_pura.json
│   ├── chivas_powerbi_theme*.json
│   ├── oso_milito_report.pbip
│   ├── oso_milito_report.Report/           # Páginas y tema (imágenes PNG/JPG ignoradas)
│   └── oso_milito_report.SemanticModel/    # Modelo TMDL y 101 medidas DAX
└── scripts/
    ├── 01_extract_chivas.py                # Partidos de Chivas (FotMob + respaldo ESPN)
    ├── 02_extract_ligamx.py                # Mediocentros DM/CM por torneo Liga MX
    ├── 03_etl_star_schema.py               # Limpieza, QA, SQLite y Star Schema
    ├── 04_eda_hipotesis_ancla.py           # Pruebas Mann-Whitney U, Hedges' g y FDR
    ├── 05_extract_spatial_fotmob.py        # Coordenadas de heatmaps y tiros (Zona 14)
    ├── 06_spatial_and_benchmark_viz.py     # Análisis espacial y SVGs en docs/figures/
    ├── 07_build_scout_and_similitud.py     # Scout Card, similitud y cantera Chivas
    ├── 08_generate_pbip_project.py         # Generador base del proyecto .pbip / TMDL
    ├── 09_generate_pitch_backgrounds.py    # Fondos de cancha calibrados 105x68 m
    ├── 10_generate_synoptic_pitches.py     # Grillas 15/18/54 zonas y TopoJSON
    ├── 11_build_radar_table.py             # Tabla larga de 8 ejes para radar
    ├── 12_build_ligamx_duplas.py           # Comparativa de duplas de 19 clubes Liga MX
    ├── powerbi_mcp_server.py               # Servidor MCP local (Tabular/ADOMD)
    └── sync_panel2_live.ps1                # Sincronización PowerShell del Panel 2
```

---

## Seguridad, Atribución de Datos y Licencia

- **Seguridad y gobierno del repositorio:** El proyecto contiene `0` credenciales o llaves reales, excluye datos crudos/binarios/retratos mediante [.gitignore](.gitignore) y sigue el protocolo [docs/SCOUTING_SCRAPER_PROTOCOL.md](docs/SCOUTING_SCRAPER_PROTOCOL.md).
- **Fuentes de datos:** Estadísticas de partidos, eventos espaciales y calificaciones consultadas desde endpoints públicos de **FotMob** y **ESPN** (1 partido de respaldo `espn_723396`).
- **Aviso legal:** Proyecto independiente sin fines de lucro, elaborado exclusivamente con propósitos académicos y de portafolio profesional. No tiene afiliación ni respaldo de la Liga MX, el Club Deportivo Guadalajara (Chivas), FotMob o ESPN.
- **Licencia:** El código fuente analítico, scripts ETL, plantillas SVG/TopoJSON propias y definiciones DAX se publican bajo licencia [MIT](LICENSE).
