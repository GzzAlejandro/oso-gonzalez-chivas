<div align="center">
  <img src="docs/assets/readme_banner.svg" alt="Club Deportivo Guadalajara · El Ancla de Milito (Fernando Oso González)" width="100%" />

  <br /><br />

  <img src="https://img.shields.io/badge/Club%20Deportivo%20Guadalajara-Dossier%20Independiente-C8102E?style=flat-square" alt="Club Deportivo Guadalajara · Dossier Independiente" />
  <img src="https://img.shields.io/badge/Liga%20MX-92%20partidos-00205B?style=flat-square" alt="Liga MX 92 partidos" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-00205B?style=flat-square&logo=python&logoColor=white" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Power%20BI-TMDL%20%2B%20DAX-D4AF37?style=flat-square&logo=powerbi&logoColor=00143D" alt="Power BI TMDL" />
  <img src="https://img.shields.io/badge/Licencia-MIT-1E293B?style=flat-square" alt="Licencia MIT" />

  <p>
    <a href="#qué-dicen-los-datos">Qué dicen los datos</a> ·
    <a href="#evidencia-visual-en-el-campo">Evidencia visual</a> ·
    <a href="#scouting-de-relevos-11-perfiles-mexicanos">Relevos MX</a> ·
    <a href="#cómo-armé-el-flujo-de-trabajo">Flujo y Power BI</a> ·
    <a href="#qué-se-queda-en-github-y-qué-en-mi-equipo">Qué se publica</a> ·
    <a href="#cómo-correrlo-desde-cero">Cómo correrlo</a>
  </p>
</div>

Cuando Gabriel Milito llegó al banquillo de Chivas, el equipo pasó de sumar `1.31` puntos por partido a `1.81`. El salto se nota rápido en los goles a favor (de `1.23` a `1.70` por juego), pero el soporte que deja adelantar líneas sin partir al equipo casi no sale en los resúmenes: pasa por los pies de **Fernando "Oso" González**.

Armé este proyecto para medir exactamente qué cambia en el Guadalajara cuando el Oso juega y cuando falta. El recorte cubre **92 partidos oficiales de Liga MX** entre el Apertura 2024 y la jornada 17 del Apertura 2026 (corte al `2026-11-22`, sin incluir la Liguilla del Ap26).

La fotografía que dejan los datos tiene dos caras claras. Con el Oso en la cancha, Chivas recibe **16.6% menos disparos desde la Zona 14** (el carril central frente al área grande) y su doble pivote con **Omar Govea** lidera toda la Liga MX en pases precisos cada 90 minutos (`106.5`, con `88.9%` de acierto). Al mismo tiempo, las métricas no esconden sus límites: el Oso arriesga poco en el envío largo (`47.0%` de efectividad, percentil `7.8`) y casi no regatea (`0.14` cada 90 minutos, percentil `12.3`). Por eso Govea asume la salida limpia y por eso también, pensando en sus 32 años, cerré el análisis con un laboratorio de scouting sobre **11 mediocentros mexicanos** entre Liga MX, Expansión MX y cantera rojiblanca.

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Qué dicen los datos

Las cifras salen de los cinco torneos registrados en [`dim_competencias.csv`](data/processed/dim_competencias.csv): `LMX_AP24` (`18` PJ), `LMX_CL25` (`17` PJ), `LMX_AP25` (`19` PJ), `LMX_CL26` (`21` PJ) y `LMX_AP26` (`17` PJ).

| Qué medí | Resultado en los datos (`data/processed/`) |
| :--- | :--- |
| Cambio de ciclo (Pre-Milito vs. Era Milito) | En `35` PJ previos, Chivas promedió `1.31` PPP, `1.23` GF/p, `1.09` GC/p y `34.3%` de porterías en cero (`1.01` xGA/p en 34 PJ con xG). En `57` PJ con Milito subió a `1.81` PPP, `1.70` GF/p, `1.12` GC/p y `36.8%` en cero (`1.06` xGA/p). |
| Efecto On/Off en la Era Milito | Con el Oso titular (`42` PJ), el equipo registró `1.76` PPP y `1.05` xGA/p (`1.12` GC/p). Cuando faltó (`10` PJ), bajó a `1.40` PPP y subió a `1.20` xGA/p (`1.30` GC/p). Entrando de cambio (`5` PJ): `3.00` PPP y `0.79` xGA/p. |
| Roles en el doble pivote (Oso + Omar Govea) | Coincidieron como titulares en `30` PJ de la Era Milito con `1.87` PPP. En pruebas Mann-Whitney U con ajuste FDR, el Oso duplica el desgaste defensivo (`5.89` vs `3.57` Acc.Def/90, `p_FDR < 0.001`, `g = 0.99`; `3.91` vs `2.47` Tkl+Int/90, `p_FDR = 0.0025`), mientras Govea manda en precisión de pase (`89.96%` vs `85.48%`, `p_FDR = 0.0025`). |
| Duplas de mediocentros en Liga MX | Entre los `19` clubes evaluados en la Era Milito (`6,923` minutos combinados en [`agg_ligamx_duplas_mediocentros.csv`](data/processed/agg_ligamx_duplas_mediocentros.csv)), Chivas (`Oso + Govea`) es **#1 en pases precisos/90 (`106.5`)** y **#3 en Índice Ancla (`62.5`)**. |
| Blindaje de Zona 14 (Ap24 a Ap26) | En los `5,697` minutos con el Oso en campo, Chivas concedió `3.76` tiros/90 en Zona 14. Sin él (`2,493` min), el volumen subió a `4.51` tiros/90, una caída de **`-16.6%`** ([`eda_blindaje_zona14_on_off.csv`](data/processed/eda_blindaje_zona14_on_off.csv)). |
| Ficha individual del Oso (Era Milito) | En `47` PJ (`3,648` min) alcanza un **Índice Ancla de `66.4`** (`#14` de la liga en la Era Milito; `#11` global con `68.4`). Sus puntos más altos son Pases Precisos/90 (`51.26`, P89.6), Entradas/90 (`2.32`, P86.4) e Intercepciones/90 (`1.38`, P85.7). |

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Evidencia visual en el campo

Estas tres gráficas vectoriales se generan directo desde [`06_spatial_and_benchmark_viz.py`](scripts/06_spatial_and_benchmark_viz.py) con coordenadas reales de partidos.

### 1. Quién pisa cada zona en el mediocampo de Chivas

<img src="docs/figures/01_mapa_calor_mediocentros_chivas.svg" alt="Mapa táctico de ocupación en cancha 105x68m: Oso González, Omar Govea y Brian Gutiérrez" width="100%" />

Fíjate en la altura promedio de las elipses: el Oso se planta en `x = 48.3 m` como último seguro antes de los centrales, Omar Govea (`x = 52.2 m`, `46.8%` en zona ancla) flota cerca para recibir la primera descarga y Brian Gutiérrez (`x = 62.5 m`) ya rompe hacia tres cuartos de cancha.

### 2. Qué pasa en la frontal del área con y sin el Oso (Era Milito)

<img src="docs/figures/02_mapa_blindaje_zona14_on_off.svg" alt="Mapa de tiros concedidos en Zona 14 con Oso ON vs OFF durante la Era Milito" width="100%" />

En el recorte específico de los `57` partidos de Milito, cuando el Oso sale del campo los tiros rivales desde la Zona 14 pasan de `3.65` a `4.07` cada 90 minutos y la peligrosidad promedio por disparo (`xG/tiro`) sube de `0.098` a `0.106`. La diferencia parece chica en un partido suelto, pero acumulada a lo largo de un torneo explica por qué el equipo sufre más transiciones cuando falta su cinco nominal.

### 3. Dónde compite dentro del Top 77 de Liga MX

<img src="docs/figures/03_cuadrante_ancla_top50_ligamx.svg" alt="Cuadrante de benchmarking de mediocentros Liga MX en Era Milito: trabajo físico vs equilibrio con balón" width="100%" />

Al cruzar trabajo destructivo (eje horizontal) contra seguridad con balón (eje vertical), el Oso (`#14`) aparece pegado al cuadrante superior derecho. Arriba de él destacan dos perfiles mexicanos jóvenes que reaparecen en el scouting de relevos: **César Garza** (`#2`) y **Fidel Ambríz** (`#18`, muy balanceado en pase).

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Scouting de relevos: 11 perfiles mexicanos

En vez de armar una lista genérica, dividí la búsqueda del Panel 3 en tres rutas reales de mercado para Chivas: cuatro Sub-23 ya probados en Primera División, cuatro jugadores mexicanos en edad pico y tres prospectos seguidos en cantera (`CD Tapatío`) o Liga de Expansión MX. Los datos viven en [`agg_panel3_shortlist_11.csv`](data/processed/agg_panel3_shortlist_11.csv) y [`fact_panel3_radar_11.csv`](data/processed/fact_panel3_radar_11.csv).

| Jugador | Club | Edad | Grupo | Índice Ancla | Tkl+Int/90 | % Pase | Lectura rápida |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **Fernando "Oso" González** | Chivas | 32 | Base | `66.4` | `3.70` | `87.3%` | Referencia titular (`#14` LMX) |
| **César Garza** | Monterrey | 21 | Sub-23 LMX | `79.6` | `4.76` | `89.0%` | Techo defensivo `#1` Sub-21 (`#2` LMX) |
| **Salvador Mariscal** | Santos Laguna | 23 | Sub-23 LMX | `65.0` | `3.97` | `87.5%` | Ancla puro casi calcado en choque (`57.6%` largo) |
| **Fidel Ambríz** | Monterrey | 23 | Sub-23 LMX | `64.6` | `3.13` | `89.2%` | Clon Sub-23 más probado (`2,535'`, `55.1%` similitud) |
| **Víctor Ríos** | Atlas | 22 | Sub-23 LMX | `53.8` | `3.75` | `84.2%` | Recuperador físico rodado (`2,030'`) |
| **Marcel Ruíz** | Toluca | 26 | Edad Pico LMX | `70.2` | `3.68` | `86.2%` | Salto de calidad en plenitud (`67.8%` pase largo) |
| **Luis Gabriel Rey** | Puebla | 24 | Edad Pico LMX | `59.2` | `3.16` | `84.3%` | Opción mixta DM/CB conocida (`7.18` Acc.Def/90) |
| **Érik Lira** | Cruz Azul | 26 | Edad Pico LMX | `58.5` | `2.33` | `89.2%` | Organizador de alto volumen (`4,084'`), menos choque |
| **Jeremy Márquez** | Cruz Azul | 26 | Edad Pico LMX | `56.8` | `3.29` | `86.4%` | Presión intermedia muy similar (`48.8%` similitud) |
| **Germán Padilla** | Dorados | 19 | Cantera / ExpMX | `63.0` | `4.15` | `83.0%` | Ancla `#1` Sub-20 en Expansión (`7.20` Acc.Def/90) |
| **Samir Inda** | Tapatío / Chivas | 19 | Cantera / ExpMX | `55.5` | `2.75` | `88.0%` | Zurdo de casa (`7.12` FotMob, `8.00` recup/90) |
| **Saúl Zamora** | CD Tapatío | 23 | Cantera / ExpMX | `54.2` | `2.14` | `88.0%` | Pivote más rodado de la filial (`1,008'`, `64.9%` largo) |

Nota sobre transparencia de datos: para Germán Padilla (Expansión MX) sus estadísticas públicas no reportan `Recuperaciones/90` ni `Ocasiones creadas/90`, así que esos dos ejes quedaron omitidos en su radar (`6` ejes visibles en lugar de `8`) en vez de rellenarlos con estimaciones. El protocolo de recolección y normalización está en [`docs/SCOUTING_SCRAPER_PROTOCOL.md`](docs/SCOUTING_SCRAPER_PROTOCOL.md).

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Cómo armé el flujo de trabajo

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#00205B', 'primaryTextColor': '#FFFFFF', 'primaryBorderColor': '#C8102E', 'lineColor': '#D4AF37', 'secondaryColor': '#C8102E', 'tertiaryColor': '#F8FAFC'}}}%%
flowchart LR
    A["FotMob + ESPN<br/>(92 PJ Liga MX + ExpMX)"] --> B["Scripts Python 01–13<br/>Extracción, QA y /90"]
    B --> C["SQLite local<br/>(no versionada)"]
    B --> D["20 CSVs procesados<br/>data/processed/"]
    B --> E["Gráficas y canchas SVG<br/>docs/figures & assets"]
    D --> F["Modelo Power BI TMDL<br/>+ scripts PS1"]
    F --> G["Panel 1 · Scout Oso<br/>(Terminado)"]
    F --> H["Panel 2 · Doble Pivote<br/>(Terminado)"]
    F --> I["Panel 3 · Scouting 11<br/>(Terminado)"]
```

El modelo semántico corre sobre archivos TMDL y [`docs/dax_measures.md`](docs/dax_measures.md) documenta las medidas repartidas en los tres paneles:

| Panel | Página | Estado actual | Qué incluye |
| :--- | :--- | :--- | :--- |
| Panel 1 | `01 · Scout Oso González` | Terminado (`11` visuales) | Ficha individual con silueta táctica, comparativa contra la mediana del Top 50 de Liga MX, radar de 8 ejes y desglose de fortalezas y brechas. |
| Panel 2 | `02 · Impacto Colectivo & Doble Pivote` | Terminado (`13` visuales) | Cruce Pre-Milito vs. Era Milito, rendimiento por pareja, mapa de tiros en Zona 14 sobre cancha propia (`105x68 m`), nube de `14,380` toques y ranking de duplas de los 19 clubes. |
| Panel 3 | `03 · Benchmarking Liga MX & Relevos` | Terminado | Ficha H2H dinámica con medallón/retratos HD, 4 KPIs comparativos, radar de 8 ejes, barras divergentes, cuadrante de sucesión y shortlist de 11 relevos con [`sync_panel3_live.ps1`](scripts/sync_panel3_live.ps1). |

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Qué se queda en GitHub y qué en mi equipo

Como este repositorio es público, separé en el [`.gitignore`](.gitignore) lo que es ingeniería reutilizable de los retratos personales y archivos pesados de mi computadora:

| Tipo de archivo | En GitHub | Solo en local | Por qué |
| :--- | :---: | :---: | :--- |
| Scripts Python `01`–`13`, servidor MCP y sincronizadores `.ps1` | Sí | Sí | Todo el pipeline de datos y modelado (`16` scripts en total). |
| Tablas limpias (`data/processed/*.csv`) | Sí | Sí | `20` archivos CSV listos para auditar o reutilizar sin volver a scrapear (sin retratos Base64). |
| Identidad visual del club, canchas SVG/PNG, TopoJSON y 3 figuras | Sí | Sí | Banner, separadores, pie editorial, escudo `chivas_7807.png` para el dossier independiente y gráficos geométricos propios en paleta Chivas. |
| Retratos de jugadores y multimedia de Power BI | **No** | **Sí** | Excluidos para no publicar fotos personales ni duplicados: `docs/assets/candidatos/`, `oso_430764.png` y cualquier `.png`/`.jpg`/`.jpeg` en `RegisteredResources/`. |
| Proyecto `.pbip` (`Report/` + `SemanticModel/` TMDL) | **Sí** | **Sí** | Incluye los 3 paneles en TMDL con parámetro `DataFolderPath` en `expressions.tmdl` y sin retratos Base64 embebidos. |
| Datos crudos y base SQLite | **No** | **Sí** | `data/raw/*`, `data/*.db*`, `powerbi/csv_para_powerbi/` y `localSettings.json` quedan ignorados para mantener ligero el repo. |

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Cómo correrlo desde cero

1. Clona el repositorio y crea un entorno virtual con Python `3.11` o superior:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

2. Si quieres recalcular las tablas desde los scripts fuente:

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
python scripts/13_build_panel3_shortlist.py
```

3. Para abrir el reporte en Power BI Desktop (`powerbi/oso_milito_report.pbip`), entra a **Transformar datos → Editar parámetros** y apunta `DataFolderPath` a tu carpeta local `data/processed/`. Si trabajas en Windows con Power BI Desktop abierto y quieres sincronizar retratos locales o actualizar medidas, puedes correr [`sync_panel2_live.ps1`](scripts/sync_panel2_live.ps1) y [`sync_panel3_live.ps1`](scripts/sync_panel3_live.ps1) sobre la instancia local de Analysis Services.

<details>
<summary>Ver estructura completa de archivos publicados en el repositorio</summary>

```text
01-osogonzalez/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── data/
│   ├── raw/.gitkeep
│   └── processed/                          # 20 CSVs del Star Schema, EDA y Panel 3
├── docs/
│   ├── SCOUTING_SCRAPER_PROTOCOL.md        # Protocolo de scouting y normalización /90
│   ├── dax_measures.md                     # Catálogo DAX y referencia del modelo
│   ├── assets/
│   │   ├── chivas_7807.png                 # Escudo del club (referencia del dossier)
│   │   ├── readme_banner.svg               # Banner institucional con KPIs y escudo
│   │   ├── divider_chivas.svg              # Separador rojiblanco y dorado
│   │   ├── readme_footer.svg               # Sello editorial de cierre
│   │   ├── cancha_*.png / .svg             # Fondos de cancha calibrados 105x68 m
│   │   ├── cancha_synoptic_*.svg           # Grillas Synoptic Panel (15/18/54 zonas)
│   │   └── cancha_shapemap_*.json          # TopoJSON para Shape Map
│   └── figures/                            # 3 gráficas SVG generadas por script 06
├── powerbi/
│   ├── .gitignore
│   ├── chivas_paleta_pura.json             # Paleta de 4 colores oficiales
│   ├── chivas_powerbi_theme.json
│   ├── chivas_powerbi_theme_claro.json
│   ├── oso_milito_report.pbip              # Proyecto Power BI de los 3 paneles
│   ├── oso_milito_report.Report/           # Páginas y tema (multimedia local ignorada)
│   └── oso_milito_report.SemanticModel/    # Modelo TMDL, parámetro DataFolderPath y DAX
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
    ├── 13_build_panel3_shortlist.py        # Shortlist de 11 relevos y radar H2H (Panel 3)
    ├── powerbi_mcp_server.py               # Servidor MCP local (Tabular/ADOMD)
    ├── sync_panel2_live.ps1                # Sincronización PowerShell del Panel 2
    └── sync_panel3_live.ps1                # Sincronización PowerShell del Panel 3
```

</details>

<img src="docs/assets/divider_chivas.svg" alt="" width="100%" />

## Fuentes, seguridad y licencia

Los registros de partidos, eventos espaciales y métricas por 90 minutos provienen de endpoints públicos de **FotMob** y **ESPN** (incluyendo `espn_723396` como respaldo del Play-In AP24). El repositorio tiene `0` credenciales, tokens o rutas locales expuestas en los archivos versionados.

Este es un proyecto personal sin fines de lucro pensado para portafolio profesional; no tiene afiliación ni respaldo de la Liga MX, el Club Deportivo Guadalajara, FotMob o ESPN. El código Python, los scripts PowerShell, las plantillas SVG/TopoJSON propias y el catálogo DAX se distribuyen bajo licencia [MIT](LICENSE).

<div align="center">
  <br />
  <img src="docs/assets/readme_footer.svg" alt="El Ancla de Milito · Informe Independiente" width="100%" />
</div>
