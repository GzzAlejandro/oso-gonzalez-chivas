# 📐 Modelo Semántico, Medidas DAX y Conexión MCP con Power BI Desktop

Documentación técnica del modelo estrella para el reporte **"El Ancla de Milito: Impacto de Fernando 'Oso' González en Chivas"**, implementado como proyecto desarrollador Power BI ([oso_milito_report.pbip](../powerbi/oso_milito_report.pbip)) y conectado mediante un **servidor MCP local** ([powerbi_mcp_server.py](../scripts/powerbi_mcp_server.py)).

---

## 1. Arquitectura Relacional (Star Schema)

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
```

### Tablas Conformadas (`data/processed/*.csv`, UTF-8-SIG)
1. **`dim_calendario`**: Calendario continuo diario (`870` días, `2024-07-06` a `2026-11-22`) marcado como tabla de fechas (`DataCategory: Time`).
2. **`dim_competencias`**: `9` torneos oficiales (`Liga MX`, `Leagues Cup`, `Concacaf Champions Cup`).
3. **`dim_oso_scout_card`**: Ficha unitaria del panel Scout izquierdo con foto oficial y escudo en Base64/URL (`DataCategory: ImageUrl`), edad (`32`), estatura (`175 cm`), contrato (`2028-06-30`), valor (`€1.2m`) y KPIs consolidados.
4. **`fact_chivas_partidos`**: `104` partidos (`41` Pre-Milito · `63` Era Milito), estado del Oso (`Titular`, `Suplente`, `Ausente`), `pareja_mediocampo` y métricas colectivas (`puntos`, `xG`, `xGA`).
5. **`fact_oso_match_logs`**: `89` partidos con participación directa de Fernando González.
6. **`fact_chivas_mediocentros_logs`**: `536` registros partido a partido de los 11 mediocampistas de Chivas (duelos terrestres, aéreos, recuperaciones, pases al último tercio).
7. **`fact_ligamx_mediocentros`**: `315` registros calificados por torneo ($\ge 450$ min) en Liga MX (`LMX_AP24` a `LMX_AP26`) con percentiles e Índice Ancla `50/50`.
8. **`agg_ligamx_top_mediocentros`**: Ranking ponderado acumulado (`77` mediocentros en Era Milito $\ge 900$ min; `81` en Global $\ge 1,350$ min).
9. **`agg_scouting_similitud_oso`**: Similitud euclidiana (`0–100%`) frente al Oso entre los `77` mediocentros calificados en Era Milito, incluyendo filtro de elegibilidad mexicana (`es_elegible_chivas`), bandera Sub-23 (`es_sub23`), `categoria_scouting` y `similitud_rank_mexicanos`.
10. **`fact_scouting_jovenes_chivas`**: Auditoría interna de `12` jóvenes y canteranos de Chivas ($\le 25$ años) con rodaje o convocatorias en 1ra división, evaluando `tkl_plus_int_p90_chivas`, `acc_def_p90_chivas`, `pases_cmp_pct_chivas` y `viabilidad_relevo_oso`.
11. **`fact_mediocentros_heatmap_coords`**: `14,380` coordenadas reales `(x, y)` de toque en cancha `105×68m` (`36` partidos con heatmap).
12. **`fact_chivas_tiros_espacial`**: `2,348` tiros espaciales en `91` partidos de Liga MX, con flag `es_zona_14` y minuto exacto `oso_en_cancha_flag`.

---

## 2. Catálogo de Medidas DAX (26 Medidas)

Todas las medidas están implementadas en formato TMDL en [definition/](../powerbi/oso_milito_report.SemanticModel/definition/) (tabla [_Medidas_DAX.tmdl](../powerbi/oso_milito_report.SemanticModel/definition/tables/_Medidas_DAX.tmdl)):

### `01. Impacto Colectivo On/Off`
```dax
Partidos Jugados = COUNTROWS(fact_chivas_partidos)

Puntos por Partido (PPP) = DIVIDE(SUM(fact_chivas_partidos[puntos]), [Partidos Jugados], BLANK())

Goles Recibidos / Partido = DIVIDE(SUM(fact_chivas_partidos[goles_contra]), [Partidos Jugados], BLANK())

xGA / Partido (Liga MX) =
AVERAGEX(
    FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xga_contra]))),
    fact_chivas_partidos[xga_contra]
)

xG / Partido (Liga MX) =
AVERAGEX(
    FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))),
    fact_chivas_partidos[xg_favor]
)

% Porterías a Cero = DIVIDE(SUM(fact_chivas_partidos[porteria_cero]), [Partidos Jugados], BLANK())

PPP con Oso Titular = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Titular")

PPP Sin Oso (Ausente) = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Ausente")

Delta PPP (Titular vs Ausente) =
IF(
    NOT(ISBLANK([PPP con Oso Titular])) && NOT(ISBLANK([PPP Sin Oso (Ausente)])),
    [PPP con Oso Titular] - [PPP Sin Oso (Ausente)],
    BLANK()
)
```

### `02. Doble Pivote y Sinergias`
```dax
PPP Doble Pivote Oso + Govea =
CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea")

PPP Oso Pivote Único =
CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso (Pivote Único)")

Minutos Totales Oso = SUM(fact_chivas_partidos[oso_minutos])

Tkl + Int / 90 (Logs Chivas) =
DIVIDE(
    SUM(fact_chivas_mediocentros_logs[tkl_plus_int]) * 90,
    SUM(fact_chivas_mediocentros_logs[minutos]),
    BLANK()
)

% Duelos Terrestres Ganados =
DIVIDE(
    SUM(fact_chivas_mediocentros_logs[duelos_terrestres_ganados]),
    SUM(fact_chivas_mediocentros_logs[duelos_terrestres_totales]),
    BLANK()
)

% Precisión de Pase (Logs) =
DIVIDE(
    SUM(fact_chivas_mediocentros_logs[pases_cmp]),
    SUM(fact_chivas_mediocentros_logs[pases_att]),
    BLANK()
)
```

### `03. Benchmarking Liga MX`
```dax
Índice Ancla Oso (Liga MX) =
CALCULATE(
    AVERAGE(fact_ligamx_mediocentros[indice_ancla_global]),
    fact_ligamx_mediocentros[es_oso_gonzalez] = 1
)

Percentil Tkl+Int Oso (Liga MX) =
CALCULATE(
    AVERAGE(fact_ligamx_mediocentros[tkl_plus_int_per90_pct_rank]),
    fact_ligamx_mediocentros[es_oso_gonzalez] = 1
)

Similitud Promedio Top Clones =
CALCULATE(
    AVERAGE(agg_scouting_similitud_oso[similitud_con_oso_pct]),
    agg_scouting_similitud_oso[es_oso_gonzalez] = 0,
    agg_scouting_similitud_oso[similitud_rank] <= 6
)

Similitud Promedio Top 5 Mexicanos =
CALCULATE(
    AVERAGE(agg_scouting_similitud_oso[similitud_con_oso_pct]),
    agg_scouting_similitud_oso[es_oso_gonzalez] = 0,
    agg_scouting_similitud_oso[es_elegible_chivas] = 1,
    agg_scouting_similitud_oso[similitud_rank_mexicanos] <= 6
)

Candidatos Mexicanos Sub-23 =
CALCULATE(
    COUNTROWS(agg_scouting_similitud_oso),
    agg_scouting_similitud_oso[es_elegible_chivas] = 1,
    agg_scouting_similitud_oso[es_sub23] = 1,
    agg_scouting_similitud_oso[es_oso_gonzalez] = 0
)
```

### `04. Blindaje Espacial y Zona 14`
```dax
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

xGA por Tiro Concedido =
DIVIDE(
    CALCULATE(SUM(fact_chivas_tiros_espacial[xg]), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)"),
    CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)"),
    BLANK()
)

Altura Promedio en Cancha (m) = AVERAGE(fact_mediocentros_heatmap_coords[x])
```

### `05. Visuales SVG Nativos` *(Categoría de datos: `ImageUrl`)*
- **`SVG Tarjeta Scout Oso`:** Renderiza la tarjeta ejecutiva lateral con arquetipo, índice Ancla `#14`, `PPP` con Govea, blindaje de Zona 14 y foco de mejora.
- **`SVG Barra Indice Ancla`:** Barra horizontal proporcional (`0–100`) en rojo carmesí para el Oso y azul celeste para el resto del Top 77 Liga MX.

---

## 3. Cómo Usar el Servidor MCP de Power BI Desktop

El servidor **`powerbi-desktop`** se registra en `%USERPROFILE%\.gemini\config\mcp_config.json` apuntando a `scripts/powerbi_mcp_server.py`.

1. **Abrir el proyecto en Power BI Desktop:** Haz doble clic en `powerbi/oso_milito_report.pbip` (al abrirse `PBIDesktopStore.exe`, el motor local `msmdsrv.exe` escucha en `localhost:<PUERTO>`).
2. **Reiniciar/recargar MCP en Antigravity (si la sesión ya estaba abierta):** En el menú de servidores MCP, recarga `powerbi-desktop`.
3. **Herramientas disponibles en vivo:**
   - `detect_powerbi_instances`: descubre automáticamente el puerto TCP de tu ventana abierta de Power BI Desktop.
   - `list_model_tables_and_measures`: audita tablas, relaciones y medidas DAX en vivo.
   - `execute_dax_query`: ejecuta consultas `EVALUATE ...` directamente contra tu sesión abierta vía ADOMD.
   - `upsert_dax_measure` / `sync_all_oso_dax_measures`: inyecta o actualiza medidas DAX en vivo en Power BI Desktop y sincroniza la definición TMDL (`definition/`).
