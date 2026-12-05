# Modelo Semántico, Medidas DAX y Conexión MCP con Power BI Desktop

Documentación técnica del modelo estrella para el dossier **"El Ancla de Milito: Impacto de Fernando 'Oso' González en Chivas"**, implementado como proyecto Power BI (`.pbip`) en [`powerbi/oso_milito_report.pbip`](../powerbi/oso_milito_report.pbip) y compatible con un servidor MCP local de consulta ([`powerbi_mcp_server.py`](../scripts/powerbi_mcp_server.py)).

---

## 1. Arquitectura Relacional (Star Schema · Solo Liga MX)

El recorte oficial audita **92 partidos de Liga MX** distribuidos en **5 torneos oficiales** (`LMX_AP24`, `LMX_CL25`, `LMX_AP25`, `LMX_CL26` y `LMX_AP26`, corte al `2026-11-22`, sin Liguilla Ap26). En el repositorio público, las rutas de lectura M están parametrizadas mediante `DataFolderPath` dentro de [`definition/`](../powerbi/oso_milito_report.SemanticModel/definition/) (`expressions.tmdl`).

```mermaid
erDiagram
    dim_calendario ||--o{ fact_chivas_partidos : "fecha (1:N)"
    dim_competencias ||--o{ fact_chivas_partidos : "torneo_id (1:N)"
    dim_competencias ||--o{ fact_ligamx_mediocentros : "torneo_id (1:N)"
    fact_chivas_partidos ||--o| fact_oso_match_logs : "match_id (1:1)"
    fact_chivas_partidos ||--o{ fact_chivas_mediocentros_logs : "match_id (1:N)"
    fact_chivas_partidos ||--o{ fact_chivas_tiros_espacial : "match_id (1:N)"
    fact_chivas_partidos ||--o{ fact_mediocentros_heatmap_coords : "match_id (1:N)"
    dim_oso_scout_card }o..o{ agg_scouting_similitud_oso : "Panel Scout / Similitud"
    agg_ligamx_top_mediocentros }o..o{ fact_ligamx_mediocentros : "Benchmarking Acumulado"
    agg_panel3_shortlist_11 ||--o{ fact_panel3_radar_11 : "player_id (1:N)"
    agg_panel3_shortlist_11 ||--o| dim_panel3_fotos_hd : "player_id (1:1)"
```

### Tablas principales del modelo (`data/processed/*.csv`, UTF-8-SIG)

1. **`dim_calendario`** (`870` filas): Calendario diario continuo (`2024-07-06` a `2026-11-22`) marcado como tabla de fechas.
2. **`dim_competencias`** (`5` filas): Los 5 torneos de Liga MX (`LMX_AP24` 18 PJ, `LMX_CL25` 17 PJ, `LMX_AP25` 19 PJ, `LMX_CL26` 21 PJ, `LMX_AP26` 17 PJ).
3. **`dim_oso_scout_card`** (`1` fila): Ficha biográfica del `#28` (edad `32`, estatura `175 cm`, contrato `2028-06-30`, valor `€1.2m`) y métricas consolidadas (campos Base64 omitidos en la versión pública).
4. **`fact_chivas_partidos`** (`92` filas): `35` PJ Pre-Milito y `57` PJ Era Milito, con estado del Oso (`Titular`, `Suplente`, `Ausente`), `pareja_mediocampo`, puntos, goles, `xG` y `xGA`.
5. **`fact_oso_match_logs`** (`78` filas): Partidos de Liga MX con minutos jugados por Fernando González.
6. **`fact_chivas_mediocentros_logs`** (`479` filas): Registros partido a partido de mediocampistas de Chivas (duelos, recuperaciones, acciones defensivas y distribución).
7. **`fact_ligamx_mediocentros`** (`315` filas): Mediocentros calificados por torneo individual en Liga MX con percentiles e Índice Ancla.
8. **`agg_ligamx_top_mediocentros`** (`234` filas): Ranking ponderado acumulado (`77` mediocentros calificados con `>= 900` min en Era Milito; `81` con `>= 1,350` min global).
9. **`agg_scouting_similitud_oso`** (`77` filas): Similitud funcional frente al Oso (`0–100%`) en la Era Milito, bandera `es_elegible_chivas`, `es_sub23` y ranking de mexicanos.
10. **`fact_scouting_jovenes_chivas`** (`12` filas): Evaluación interna de jóvenes y canteranos de Chivas (`<= 25` años).
11. **`fact_mediocentros_heatmap_coords`** (`14,380` filas): Coordenadas reales `(x, y)` de toque sobre cancha `105×68 m`.
12. **`fact_chivas_tiros_espacial`** (`2,348` filas): Disparos propios y concedidos con coordenada, `xG`, bandera `es_zona_14` y minuto exacto `oso_en_cancha_flag`.
13. **`fact_radar_mediocentros`** (`1,920` filas): Serie larga de 8 ejes por jugador/alcance para radar de Liga MX.
14. **`agg_ligamx_duplas_mediocentros`** (`56` filas): Comparativa de dobles pivotes por club de Liga MX (`19` clubes en Era Milito).
15. **`agg_panel3_shortlist_11`** (`12` filas): Ficha base del Oso + los `11` candidatos mexicanos del Panel 3.
16. **`fact_panel3_radar_11`** (`102` filas): Ejes de radar H2H (`8` ejes por jugador; `6` públicos en el caso de Germán Padilla) más referencia Mediana Top 50.
17. **`dim_panel3_fotos_hd`** (tabla interna oculta del modelo): Almacena fragmentos de imagen local para Panel 3; en el repositorio público conserva únicamente el esquema vacío por diseño.

---

## 2. Catálogo de Medidas DAX (`119` Medidas en `_Medidas_DAX.tmdl`)

Todas las medidas residen en formato TMDL dentro de [`_Medidas_DAX.tmdl`](../powerbi/oso_milito_report.SemanticModel/definition/tables/_Medidas_DAX.tmdl), organizadas en **10 carpetas funcionales**:

| Carpeta en el modelo | Medidas | Propósito en los 3 paneles |
| :--- | :---: | :--- |
| `00. Estadísticas Individuales Oso` | `29` | Volúmenes totales, tasas `/90` y porcentajes individuales del `#28`. |
| `01. Impacto Colectivo On/Off` | `10` | `PPP`, goles, `xG`, `xGA` y porterías a cero según estatus del Oso. |
| `02. Doble Pivote y Sinergias` | `21` | Comparativas de parejas en mediocampo (`Oso + Govea` vs. otros socios). |
| `03. Benchmarking Liga MX` | `5` | Índice Ancla y percentiles frente al corte de mediocentros Liga MX. |
| `04. Blindaje Espacial y Zona 14` | `14` | Disparos concedidos/90, `xGA` en Zona 14 y altura espacial promedio. |
| `05. Visuales SVG Nativos` | `3` | Fichas y barras vectoriales embebidas (`DataCategory: ImageUrl`). |
| `06. Ficha Dinámica Oso` | `5` | Textos y rangos dinámicos del Panel 1 (`01 · Scout Oso González`). |
| `07. Gráfico de Radar` | `7` | Ejes y comparativas de radar de 8 dimensiones para Panel 1. |
| `08. Ficha Colectiva Panel 2` | `7` | KPIs, duplas Liga MX y lecturas de Zona 14 en Panel 2. |
| `09. Panel 3 · Scouting H2H` | `18` | Deltas cara a cara, barras divergentes, edad, dictamen e imagen HD en Panel 3. |

### Medidas representativas clave

```dax
Partidos Jugados = COUNTROWS(fact_chivas_partidos)

Puntos por Partido (PPP) = DIVIDE(SUM(fact_chivas_partidos[puntos]), [Partidos Jugados], BLANK())

PPP con Oso Titular = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Titular")

PPP Sin Oso (Ausente) = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Ausente")

PPP Doble Pivote Oso + Govea =
CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea")

Tiros Concedidos en Zona 14 =
CALCULATE(
    COUNTROWS(fact_chivas_tiros_espacial),
    fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)",
    fact_chivas_tiros_espacial[es_zona_14] = 1
)

Tiros Zona 14 / 90 (Con Oso ON) =
VAR MinOn = SUM(fact_chivas_partidos[oso_minutos])
VAR TirosZ14On =
    CALCULATE([Tiros Concedidos en Zona 14], fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1)
RETURN
DIVIDE(TirosZ14On * 90, MinOn, BLANK())
```

---

## 3. Apertura del `.pbip` y Conexión MCP Local

1. Abre [`powerbi/oso_milito_report.pbip`](../powerbi/oso_milito_report.pbip) en **Power BI Desktop** y ajusta el parámetro **`DataFolderPath`** (*Transformar datos -> Editar parámetros*) apuntando a tu carpeta local `data/processed/`.
2. Si deseas sincronizar retratos locales o inspeccionar medidas en vivo en Windows sobre el motor Tabular local (`msmdsrv.exe`), ejecuta [`sync_panel2_live.ps1`](../scripts/sync_panel2_live.ps1) o [`sync_panel3_live.ps1`](../scripts/sync_panel3_live.ps1).
3. El script [`scripts/powerbi_mcp_server.py`](../scripts/powerbi_mcp_server.py) expone utilidades locales (`detect_powerbi_instances`, `list_model_tables_and_measures`, `execute_dax_query`, `upsert_dax_measure`, `sync_all_oso_dax_measures`) para auditar y mantener sincronizado el catálogo TMDL vía ADOMD.
