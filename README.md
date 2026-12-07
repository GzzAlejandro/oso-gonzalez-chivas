<div align="center">
  <img src="docs/assets/readme_banner.png" alt="Club Deportivo Guadalajara · Dossier Técnico #28: El Ancla de Milito (Fernando Oso González)" width="100%" />

  <p>
    <a href="https://gzzalejandro.github.io/oso-gonzalez-chivas/"><strong>🌐 Ver Dossier Web Interactivo</strong></a> ·
    <a href="#resumen-ejecutivo-para-dirección-deportiva">Resumen ejecutivo</a> ·
    <a href="#aplicación-web-interactiva-github-pages">App web interactiva</a> ·
    <a href="#análisis-táctico-y-estadístico-en-python">Láminas tácticas (Python)</a> ·
    <a href="#tablero-ejecutivo-en-power-bi">Tablero Power BI</a> ·
    <a href="#identidad-visual-y-arquitectura-de-datos">Branding y arquitectura</a> ·
    <a href="#cómo-reproducirlo-desde-cero">Reproducibilidad</a>
  </p>
</div>

---

## Resumen ejecutivo para Dirección Deportiva

Con la llegada de Gabriel Milito al banquillo del Guadalajara, el rendimiento del equipo en Liga MX pasó de `1.31` puntos por partido (`35` PJ previos) a `1.81` (`57` PJ), impulsado por una mayor producción ofensiva (`1.23` a `1.70` GF/p). Detrás de ese adelantamiento de líneas opera un mecanismo silencioso de equilibrio: la cobertura central de **Fernando "Oso" González (#28)** y su sociedad en doble pivote con **Omar Govea**.

Este dossier audita **92 partidos oficiales de Liga MX** entre el Apertura 2024 y la jornada 17 del Apertura 2026 (corte al `2026-11-22`, excluyendo Liguilla Ap26) para responder tres decisiones técnicas de primer equipo: **qué cambia sin el Oso en el bloque defensivo**, **cómo se complementa con Govea frente al resto de la liga** y **qué mediocentros mexicanos ofrecen relevo real a mediano plazo** considerando sus 32 años.

| Dimensión evaluada | Evidencia verificada en datos (`data/processed/`) |
| :--- | :--- |
| **Cambio de ciclo (Pre-Milito vs. Era Milito)** | En `35` PJ previos: `1.31` PPP, `1.23` GF/p, `1.09` GC/p y `34.3%` de porterías en cero (`1.01` xGA/p en 34 PJ con xG). En `57` PJ de la Era Milito: `1.81` PPP, `1.70` GF/p, `1.12` GC/p y `36.8%` en cero (`1.06` xGA/p). |
| **Efecto On/Off en la Era Milito** | Como titular (`42` PJ): `1.76` PPP y `1.05` xGA/p (`1.12` GC/p). Cuando estuvo ausente (`10` PJ): bajó a `1.40` PPP y subió a `1.20` xGA/p (`1.30` GC/p). Ingresando de relevo (`5` PJ): `3.00` PPP y `0.79` xGA/p. |
| **División de trabajo en el doble pivote** | Oso y Omar Govea iniciaron juntos `30` PJ de Liga MX con `1.87` PPP. En pruebas Mann-Whitney U con ajuste FDR, el Oso duplica el desgaste sin balón (`5.89` vs `3.57` Acc.Def/90, `p_FDR < 0.001`, `g = 0.99`; `3.91` vs `2.47` Tkl+Int/90, `p_FDR = 0.0025`), mientras Govea manda en seguridad de entrega (`89.96%` vs `85.48%`, `p_FDR = 0.0025`). |
| **Benchmarking de duplas en Liga MX** | Entre los `19` clubes evaluados en la Era Milito (`6,923` min combinados en [`agg_ligamx_duplas_mediocentros.csv`](data/processed/agg_ligamx_duplas_mediocentros.csv)), Chivas (`Oso + Govea`) es **#1 en pases precisos/90 (`106.5`)** y **#3 en Índice Ancla (`62.5`)**. |
| **Blindaje de Zona 14 (Ap24 a Ap26)** | En `5,697` min con el Oso en campo, Chivas concedió `3.76` tiros/90 en Zona 14; sin él (`2,493` min), el volumen subió a `4.51` tiros/90, una reducción de **`-16.6%`** ([`eda_blindaje_zona14_on_off.csv`](data/processed/eda_blindaje_zona14_on_off.csv)). |
| **Diagnóstico individual (#28 en Era Milito)** | En `47` PJ (`3,648` min) registra un **Índice Ancla de `66.4`** (`#14` de 77 mediocentros de Liga MX; `#11` global con `68.4`). Máximas fortalezas: Pases Precisos/90 (`51.26`, P89.6), Entradas/90 (`2.32`, P86.4) e Intercepciones/90 (`1.38`, P85.7). Brechas: `% Pase Largo` (`47.0%`, P7.8) y regates (`0.14/90`, P12.3). |

---

## Análisis táctico y estadístico en Python

Las cinco láminas editoriales se generan directamente desde [`scripts/14_generate_club_dossier_charts.py`](scripts/14_generate_club_dossier_charts.py) con **`mplsoccer`**, **`matplotlib`**, **`adjustText`** y **`highlight_text`** a `300 DPI`, siguiendo la paleta calibrada de Chivas en [`docs/BRAND_GUIDELINES.md`](docs/BRAND_GUIDELINES.md).

### 1. Ocupación espacial del mediocampo (`105 × 68 m`)

<img src="docs/figures/01_ocupacion_tactica_mediocampo.png" alt="Mapa táctico KDE de ocupación en cancha para Oso González, Omar Govea y Brian Gutiérrez" width="100%" />

El Oso fija su centroide en **`x̄ = 48.3 m`** (`43.4%` de sus `2,445` toques dentro de la Zona Ancla), funcionando como último seguro por delante de los centrales. **Omar Govea** (`x̄ = 52.2 m`, `46.8%` en Zona Ancla) orbita apenas cuatro metros por delante para recibir y distribuir con tiempo, liberando a **Brian Gutiérrez** (`x̄ = 62.5 m`, `40.1%` en último tercio) para pisar entre líneas sin desproteger la transición defensiva.

### 2. Blindaje de Zona 14 en la Era Milito (`ON vs. OFF`)

<img src="docs/figures/02_blindaje_zona14_on_off.png" alt="Comparativa de disparos concedidos en Zona 14 con Oso en cancha vs sin Oso durante la Era Milito" width="100%" />

En los `57` partidos de Milito, la presencia del Oso reduce tanto el volumen frontal en Zona 14 (`3.65` vs `4.07` tiros/90, **`-10.3%`** en su ciclo y **`-16.6%`** en el acumulado Ap24–Ap26) como la calidad de cada remate concedido (`0.098` vs `0.106` xG/tiro) y los goles esperados por 90 minutos (`1.05` vs `1.14` xGA/90).

### 3. Perfil percentil y dictamen técnico (`PyPizza`)

<img src="docs/figures/03_perfil_percentil_oso_pypizza.png" alt="Gráfico PyPizza de percentiles de Fernando Oso González frente a 77 mediocentros de Liga MX" width="100%" />

El perfil de percentiles confirma por qué no conviene pedirle lanzamientos largos de 40 metros (`47.0%`, `P7.8`) ni conducción de ruptura: su valor competitivo reside en ganar la primera pelota dividida (`P86` en entradas e intercepciones) y entregar limpio al socio inmediato (`51.26` pases precisos/90, `P89.6`).

### 4. Benchmarking individual (`N = 77`) y duplas de la liga (`19` clubes)

<img src="docs/figures/04_benchmark_ligamx_anclas_y_duplas.png" alt="Cuadrante de mediocentros Liga MX y ecosistema de dobles pivotes en 19 clubes" width="100%" />

En el cuadrante individual, **Fernando González (`#14`)** sostiene el cuadrante de **Anclas Élite** por encima del umbral 50 en trabajo destructivo y seguridad de pase; arriba de él aparecen dos objetivos estratégicos Sub-23 mexicanos (**César Garza `#2`** y **Marcel Ruíz `#12`**). En el gráfico derecho, la sociedad **Oso + Govea** lidera a toda la Primera División en pases precisos por 90 minutos (`106.5`, `#1 LMX`).

### 5. Matriz de sucesión sobre 11 perfiles mexicanos

<img src="docs/figures/05_matriz_sucesion_11_relevos.png" alt="Matriz de sucesión y ranking Índice Ancla de 11 candidatos mexicanos frente al Oso González" width="100%" />

Al cruzar **Índice Ancla** contra **Similitud Coseno**, surgen dos decisiones claras para Secretaría Técnica: **César Garza** (`79.6` Índice Ancla, `21` años, Monterrey) representa el salto generacional de mayor techo defensivo de la liga, mientras **Fidel Ambríz** (`55.1%` similitud, `2,535'`) y **Salvador Mariscal** (`3.97` Tkl+Int/90) replican con mayor fidelidad el molde posicional del Oso. En casa, **Samir Inda** (`19` años, perfil zurdo) destaca como proyecto formativo en `CD Tapatío / Chivas`.

---

## Tablero ejecutivo en Power BI

El proyecto incluye un reporte completo en formato **`.pbip` (TMDL + DAX)** con 3 vistas conectadas al mismo modelo estrella (`docs/dax_measures.md`):

<table>
  <tr>
    <td width="50%" valign="top">
      <strong>Panel 1 · Ficha Individual Scout (#28)</strong><br />
      <img src="docs/screenshots/panel_01_scout_oso_gonzalez.jpg" alt="Power BI Panel 1: Scout Oso González" width="100%" />
      <p><sub>Tarjeta biográfica, 8 KPIs por 90 minutos, distribución térmica en 15 zonas tácticas de cancha y radar comparativo de 8 ejes contra la mediana del Top 50 de Liga MX.</sub></p>
    </td>
    <td width="50%" valign="top">
      <strong>Panel 2 · Impacto Colectivo &amp; Doble Pivote</strong><br />
      <img src="docs/screenshots/panel_02_doble_pivote_zona14.jpg" alt="Power BI Panel 2: Impacto Colectivo y Doble Pivote" width="100%" />
      <p><sub>Segmentador Pre-Milito vs. Era Milito, rendimiento por pareja en mediocampo (Oso + Govea <code>1.87 PPP</code> en Era Milito / <code>1.97 PPP</code> global en el corte), mapa posicional de 14,380 toques, shotmap de Zona 14 y ranking de 19 duplas.</sub></p>
    </td>
  </tr>
  <tr>
    <td colspan="2" valign="top">
      <strong>Panel 3 · Laboratorio H2H y Scouting de 11 Relevos Mexicanos</strong><br />
      <img src="docs/screenshots/panel_03_benchmarking_relevos.jpg" alt="Power BI Panel 3: Benchmarking Liga MX y Relevos" width="100%" />
      <p><sub>Comparador dinámico frente a frente contra los 11 candidatos mexicanos: foto HD circular (o medallón Chivas en vista general), 4 KPIs delta, radar superpuesto de 8 ejes, barras divergentes por métrica, cuadrante de sucesión y dictamen automatizado de scouting.</sub></p>
    </td>
  </tr>
</table>

---

## Shortlist de sucesión: 11 perfiles mexicanos

La evaluación en [`agg_panel3_shortlist_11.csv`](data/processed/agg_panel3_shortlist_11.csv) y [`fact_panel3_radar_11.csv`](data/processed/fact_panel3_radar_11.csv) ordena el mercado mexicano en tres rutas accionables:

| Jugador | Club | Edad | Ruta de mercado | Índice Ancla | Tkl+Int/90 | % Pase | Lectura rápida para Secretaría Técnica |
| :--- | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **Fernando "Oso" González** | Chivas | 32 | Base | `66.4` | `3.70` | `87.3%` | Referencia titular (`#14` LMX) |
| **César Garza** | Monterrey | 21 | Sub-23 LMX | `79.6` | `4.76` | `89.0%` | Techo defensivo `#1` Sub-21 (`#2` LMX) |
| **Salvador Mariscal** | Santos Laguna | 23 | Sub-23 LMX | `65.0` | `3.97` | `87.5%` | Ancla puro calcado en choque (`57.6%` largo) |
| **Fidel Ambríz** | Monterrey | 23 | Sub-23 LMX | `64.6` | `3.13` | `89.2%` | Clon Sub-23 más probado (`2,535'`, `55.1%` similitud) |
| **Víctor Ríos** | Atlas | 22 | Sub-23 LMX | `53.8` | `3.75` | `84.2%` | Recuperador físico rodado (`2,030'`) |
| **Marcel Ruíz** | Toluca | 26 | Edad Pico LMX | `70.2` | `3.68` | `86.2%` | Salto de calidad en plenitud (`67.8%` pase largo) |
| **Luis Gabriel Rey** | Puebla | 24 | Edad Pico LMX | `59.2` | `3.16` | `84.3%` | Opción interna DM/CB conocida (`7.18` Acc.Def/90) |
| **Érik Lira** | Cruz Azul | 26 | Edad Pico LMX | `58.5` | `2.33` | `89.2%` | Organizador de alto volumen (`4,084'`), menos choque |
| **Jeremy Márquez** | Cruz Azul | 26 | Edad Pico LMX | `56.8` | `3.29` | `86.4%` | Presión intermedia muy similar (`48.8%` similitud) |
| **Germán Padilla** | Dorados | 19 | Cantera / ExpMX | `63.0` | `4.15` | `83.0%` | Ancla `#1` Sub-20 en Expansión (`7.20` Acc.Def/90) |
| **Samir Inda** | Tapatío / Chivas | 19 | Cantera / ExpMX | `55.5` | `2.75` | `88.0%` | Zurdo de casa (`7.12` FotMob, `8.00` recup/90) |
| **Saúl Zamora** | CD Tapatío | 23 | Cantera / ExpMX | `54.2` | `2.14` | `88.0%` | Pivote más rodado de la filial (`1,008'`, `64.9%` largo) |

> **Transparencia metodológica:** Para **Germán Padilla** (Expansión MX), las fuentes públicas no reportan `Recuperaciones/90` ni `Ocasiones creadas/90`. Se omitieron esos dos ejes en su radar (`6` de `8`) en lugar de imputarlos sintéticamente. El detalle completo de recolección y normalización vive en [`docs/SCOUTING_SCRAPER_PROTOCOL.md`](docs/SCOUTING_SCRAPER_PROTOCOL.md).

---

## Identidad visual y arquitectura de datos

El sistema completo (gráficas Python, portada del repositorio y tema Power BI) comparte la guía [`docs/BRAND_GUIDELINES.md`](docs/BRAND_GUIDELINES.md): superficie editorial clara (`#FAF9F6` / `#FFFFFF`), Rojo Chivas (`#C8102E`) para acciones ancla e identidad del club, Azul Marino institucional (`#00205B`) para comparativas y encabezados, y Oro Escudo envejecido (`#B8860B`) para goles y marcadores clave.

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#FAF9F6', 'primaryTextColor': '#00205B', 'primaryBorderColor': '#00205B', 'lineColor': '#C8102E', 'secondaryColor': '#F2F4F0', 'tertiaryColor': '#FFFFFF'}}}%%
flowchart LR
    A["FotMob + ESPN<br/>(92 PJ Liga MX + ExpMX)"] --> B["ETL y Pruebas Estadísticas<br/>Scripts Python 01–07, 11–13"]
    B --> C["SQLite local<br/>(no versionada)"]
    B --> D["20 CSVs procesados<br/>data/processed/"]
    D --> E["Suite Visual Python 300 DPI<br/>Script 14 (mplsoccer)"]
    D --> F["Modelo Power BI TMDL<br/>+ scripts .ps1"]
    E --> G["5 Láminas Editoriales<br/>docs/figures/"]
    F --> H["3 Paneles Ejecutivos<br/>docs/screenshots/"]
```

### Exploración rápida por carpeta

Cada directorio incluye un `README.md` sencillo con el detalle de sus archivos:

| Carpeta | Qué encuentras dentro |
| :--- | :--- |
| [`data/`](data/) y [`data/processed/`](data/processed/) | `20` CSVs auditados (`92` PJ Liga MX, `14,380` toques, `2,348` tiros, `77` MC y `11` relevos). |
| [`docs/`](docs/) | Manual de marca Rojiblanco, diccionario de `119` medidas DAX y protocolo de scouting. |
| [`docs/figures/`](docs/figures/) y [`docs/screenshots/`](docs/screenshots/) | `5` láminas editoriales PNG a `300 DPI` (`mplsoccer`) y capturas Power BI Desktop. |
| [`powerbi/`](powerbi/) | Proyecto `.pbip` en TMDL (`DataFolderPath` parametrizado) y temas JSON de Chivas. |
| [`scripts/`](scripts/) | Pipeline ETL, análisis estadístico, generadores `.pbip` y compiladores web (`15` y `16`). |
| [`web/`](web/) | Aplicación web estática HTML/CSS/JS Zero-CDN desplegada en GitHub Pages (`?v=11`). |

---

## Aplicación web interactiva (GitHub Pages)

El proyecto incluye una aplicación web estática Zero-CDN publicada en **[gzzalejandro.github.io/oso-gonzalez-chivas](https://gzzalejandro.github.io/oso-gonzalez-chivas/)** (`web/`, desplegada mediante [`.github/workflows/pages.yml`](.github/workflows/pages.yml)) con paridad 1:1 frente al modelo DAX y analítica interactiva adicional:

- **Panel 01 · Scout Oso González:** selector por era (`Era Milito`, `Pre-Milito`, `Global`) y torneo, slider temporal de partidos con ficha individual de partido, mapa de calor táctico (`15` zonas + puntos reales) y radar de `8` ejes + pastel percentil.
- **Panel 02 · Impacto Colectivo & Doble Pivote:** balance partido a partido, comparación de parejas (`Oso + Omar Govea` frente a `19` duplas Liga MX), mapa posicional de toques, shotmap de Zona 14 (`612` tiros Era Milito) y bloque exclusivo de sinergia `#28 + #6`.
- **Panel 03 · Benchmarking Liga MX & Plan de Sucesión:** filtro encadenado por ruta de mercado, comparativa simultánea de hasta `4` relevos frente al `#28 Oso` (Radar H2H, Evolución Ap24–Ap26, Ventaja Percentil / Pases-Tiros-xG, Cuadrante sobre `77` mediocentros) y mapa de calor de `11` percentiles.

Para regenerar el payload determinista (`web/data/dossier_oso_payload.json` y `.js`) o las rutas locales de escudos/activos ejecuta `python scripts/15_build_web_payload.py` y `python scripts/16_build_web_assets.py`.

### Política de publicación en GitHub vs. entorno local

| Tipo de artefacto | En GitHub | Solo local | Justificación |
| :--- | :---: | :---: | :--- |
| Scripts Python `01`–`14`, servidor MCP y sincronizadores `.ps1` | **Sí** | Sí | Pipeline reproducible de extracción, análisis, gráficas `mplsoccer` y modelado (`17` scripts). |
| Tablas limpias (`data/processed/*.csv`) | **Sí** | Sí | `20` archivos CSV listos para auditar sin re-scrapear (columnas Base64 vacías). |
| Manual de marca, portada/pie editorial, capturas y 5 láminas PNG | **Sí** | Sí | `docs/BRAND_GUIDELINES.md`, escudo `chivas_7807.png`, canchas calibradas, `docs/figures/` y `docs/screenshots/`. |
| Retratos crudos de jugadores y multimedia pesada de Power BI | **No** | **Sí** | Excluidos en `.gitignore` (`docs/assets/candidatos/`, `oso_430764.png`, `RegisteredResources/*.png|jpg`). |
| Proyecto `.pbip` (`Report/` + `SemanticModel/` TMDL) | **Sí** | Sí | Versionado con parámetro `DataFolderPath` en `expressions.tmdl` y sin retratos Base64 embebidos. |
| Scrapes crudos y base SQLite | **No** | **Sí** | `data/raw/*`, `data/*.db*`, `localSettings.json` ignorados para mantener el repositorio limpio y ligero. |

<details>
<summary>Ver estructura completa del repositorio</summary>

```text
01-osogonzalez/
├── .gitignore
├── LICENSE
├── README.md
├── requirements.txt
├── data/
│   ├── README.md
│   ├── raw/.gitkeep
│   └── processed/                          # README.md + 20 CSVs del Star Schema, EDA y Panel 3
├── docs/
│   ├── README.md
│   ├── BRAND_GUIDELINES.md                 # Manual de identidad visual Rojiblanca (CDG #28)
│   ├── SCOUTING_SCRAPER_PROTOCOL.md        # Protocolo de scouting y normalización /90
│   ├── dax_measures.md                     # Catálogo de 119 medidas DAX y servidor MCP
│   ├── assets/
│   │   ├── README.md
│   │   ├── chivas_7807.png                 # Escudo oficial para dossier independiente
│   │   ├── readme_banner.png               # Portada editorial blanco-rojiblanca (PNG)
│   │   ├── readme_footer.png               # Sello editorial de cierre (PNG)
│   │   ├── cancha_*.png / .svg             # Fondos de cancha calibrados 105x68 m
│   │   ├── cancha_synoptic_*.svg           # Grillas Synoptic Panel (15/18/54 zonas)
│   │   └── cancha_shapemap_*.json          # TopoJSON para Shape Map
│   ├── figures/                            # README.md + 5 láminas PNG a 300 DPI (mplsoccer)
│   └── screenshots/                        # README.md + capturas de los 3 paneles Power BI
├── powerbi/
│   ├── README.md
│   ├── .gitignore
│   ├── chivas_paleta_pura.json             # Paleta de colores oficiales
│   ├── chivas_powerbi_theme.json
│   ├── chivas_powerbi_theme_claro.json
│   ├── oso_milito_report.pbip              # Proyecto Power BI de los 3 paneles
│   ├── oso_milito_report.Report/           # Páginas y tema (multimedia local ignorada)
│   └── oso_milito_report.SemanticModel/    # Modelo TMDL, parámetro DataFolderPath y DAX
└── scripts/
    ├── README.md
    ├── 01_extract_chivas.py                # Partidos de Chivas (FotMob + respaldo ESPN)
    ├── 02_extract_ligamx.py                # Mediocentros DM/CM por torneo Liga MX
    ├── 03_etl_star_schema.py               # Limpieza, QA, SQLite y Star Schema
    ├── 04_eda_hipotesis_ancla.py           # Pruebas Mann-Whitney U, Hedges' g y FDR
    ├── 05_extract_spatial_fotmob.py        # Coordenadas de heatmaps y tiros (Zona 14)
    ├── 06_spatial_and_benchmark_viz.py     # Métricas espaciales de ocupación y Zona 14
    ├── 07_build_scout_and_similitud.py     # Scout Card, similitud y cantera Chivas
    ├── 08_generate_pbip_project.py         # Generador base del proyecto .pbip / TMDL
    ├── 09_generate_pitch_backgrounds.py    # Fondos de cancha calibrados 105x68 m
    ├── 10_generate_synoptic_pitches.py     # Grillas 15/18/54 zonas y TopoJSON
    ├── 11_build_radar_table.py             # Tabla larga de 8 ejes para radar
    ├── 12_build_ligamx_duplas.py           # Comparativa de duplas de 19 clubes Liga MX
    ├── 13_build_panel3_shortlist.py        # Shortlist de 11 relevos y radar H2H (Panel 3)
    ├── 14_generate_club_dossier_charts.py  # Láminas editoriales 300 DPI con mplsoccer
    ├── powerbi_mcp_server.py               # Servidor MCP local (Tabular/ADOMD)
    ├── sync_panel2_live.ps1                # Sincronización PowerShell del Panel 2
    └── sync_panel3_live.ps1                # Sincronización PowerShell del Panel 3
```

</details>

---

## Cómo reproducirlo desde cero

1. Clona el repositorio y prepara un entorno con Python `3.11+`:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

2. Regenera los datos procesados y las cinco láminas editoriales en Python:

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
python scripts/14_generate_club_dossier_charts.py
```

3. Para abrir el tablero en Power BI Desktop (`powerbi/oso_milito_report.pbip`), entra a **Transformar datos -> Editar parámetros** y apunta `DataFolderPath` a tu ruta local `data/processed/`. En Windows, con Power BI Desktop abierto, [`sync_panel2_live.ps1`](scripts/sync_panel2_live.ps1) y [`sync_panel3_live.ps1`](scripts/sync_panel3_live.ps1) permiten sincronizar retratos locales o actualizar medidas en vivo sobre Analysis Services.

---

## Fuentes, independencia, autoría y licencia

Los registros de partidos, mapas de toques, eventos de disparo y métricas por 90 minutos proceden de datos públicos de **FotMob** y **ESPN** (incluido `espn_723396` como respaldo del Play-In AP24). El repositorio versionado mantiene `0` credenciales, tokens o rutas locales expuestas.

**Autoría y Análisis:** **Oscar Alejandro Gonzalez Carrillo**. Este dossier es un proyecto personal de portafolio en analítica deportiva **sin fines de lucro**, sin afiliación ni patrocinio del Club Deportivo Guadalajara, la Liga MX, FotMob o ESPN; las fotografías y escudos en `web/assets/` se emplean únicamente con fines ilustrativos y sus derechos pertenecen a sus respectivos titulares. El código Python, los scripts PowerShell, la aplicación web (`web/`), las plantillas propias y el catálogo DAX se publican bajo licencia [MIT](LICENSE).

<div align="center">
  <br />
  <img src="docs/assets/readme_footer.png" alt="El Ancla de Milito · CDG Inteligencia Deportiva (Dossier #28)" width="100%" />
</div>
