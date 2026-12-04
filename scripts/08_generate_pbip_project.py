"""
Etapa 4 (Parte B): Generador del Proyecto Power BI (.pbip / SemanticModel / Report)
conectado a los CSVs del Star Schema en `data/processed/`, con 24 medidas DAX
(incluyendo tarjetas SVG nativas para el panel tipo Scout de Fernando "Oso" González)
y validación mediante el motor Tabular oficial de Power BI Desktop.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PBI_DIR = BASE_DIR / "powerbi"
SM_DIR = PBI_DIR / "oso_milito_report.SemanticModel"
RPT_DIR = PBI_DIR / "oso_milito_report.Report"

def resolver_pbi_bin_dir() -> Path:
    """Resuelve dinámicamente la carpeta `bin` de Power BI Desktop instalada vía Appx."""
    try:
        res = subprocess.run(
            [
                "powershell",
                "-NoProfile",
                "-Command",
                "(Get-AppxPackage Microsoft.MicrosoftPowerBIDesktop | Select-Object -First 1 -ExpandProperty InstallLocation)",
            ],
            capture_output=True,
            text=True,
            timeout=10,
        )
        loc = res.stdout.strip()
        if loc:
            cand = Path(loc) / "bin"
            if (cand / "Microsoft.PowerBI.Tabular.dll").exists():
                return cand
    except Exception:
        pass
    return Path(
        r"C:\Program Files\WindowsApps\Microsoft.MicrosoftPowerBIDesktop_2.160.1151.0_x64__8wekyb3d8bbwe\bin"
    )


PBI_BIN_DIR = resolver_pbi_bin_dir()


def mapear_tipo_tabular(dtype: Any, nombre_col: str) -> str:
    """Convierte tipos de pandas a tipos de datos oficiales de Tabular (TOM)."""
    if nombre_col == "fecha" or "fecha_nacimiento" in nombre_col or "fin_contrato" in nombre_col:
        return "dateTime"
    if pd.api.types.is_integer_dtype(dtype):
        return "int64"
    if pd.api.types.is_float_dtype(dtype):
        return "double"
    return "string"


def mapear_tipo_m(tipo_tom: str) -> str:
    """Mapea tipo Tabular hacia tipos Power Query M."""
    return {
        "int64": "Int64.Type",
        "double": "type number",
        "dateTime": "type date",
        "string": "type text",
    }[tipo_tom]


def construir_particion_m(nombre_csv: str, columnas: list[dict[str, str]]) -> dict[str, Any]:
    """Genera expresión M de Power Query apuntando al CSV local en data/processed."""
    ruta_csv = str((PROCESSED_DIR / nombre_csv).resolve()).replace("\\", "\\\\")
    pares_tipos = ", ".join([f'{{"{c["name"]}", {mapear_tipo_m(c["dataType"])}}}' for c in columnas])
    expresion = [
        "let",
        f'    Origen = Csv.Document(File.Contents("{ruta_csv}"), [Delimiter=",", Columns={len(columnas)}, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),',
        '    Encabezados = Table.PromoteHeaders(Origen, [PromoteAllScalars=true]),',
        f'    Tipos = Table.TransformColumnTypes(Encabezados, {{{pares_tipos}}})',
        "in",
        "    Tipos",
    ]
    return {
        "name": f"Partition_{nombre_csv.replace('.csv', '')}",
        "mode": "import",
        "source": {"type": "m", "expression": expresion},
    }


def construir_tabla_bim(
    nombre_tabla: str, nombre_csv: str, medidas: list[dict[str, Any]] | None = None
) -> dict[str, Any]:
    """Construye la definición JSON de una tabla Tabular desde su CSV."""
    df = pd.read_csv(PROCESSED_DIR / nombre_csv, nrows=200)
    columnas: list[dict[str, Any]] = []

    for col in df.columns:
        tipo_tom = mapear_tipo_tabular(df[col].dtype, col)
        col_def: dict[str, Any] = {
            "name": col,
            "dataType": tipo_tom,
            "sourceColumn": col,
            "summarizeBy": "none",
        }
        if tipo_tom == "dateTime":
            col_def["formatString"] = "yyyy-mm-dd"
        if col.endswith("_url") or col.endswith("_base64"):
            col_def["dataCategory"] = "ImageUrl"
        columnas.append(col_def)

    tabla: dict[str, Any] = {
        "name": nombre_tabla,
        "columns": columnas,
        "partitions": [construir_particion_m(nombre_csv, [{"name": c["name"], "dataType": c["dataType"]} for c in columnas])],
    }
    if nombre_tabla == "dim_calendario":
        tabla["dataCategory"] = "Time"
        for c in tabla["columns"]:
            if c["name"] == "fecha":
                c["isKey"] = True
    if medidas:
        tabla["measures"] = medidas
    return tabla


def catalogo_medidas_dax() -> list[dict[str, Any]]:
    """Define las 52 medidas DAX documentadas del proyecto (26 individuales + 26 tácticas)."""
    return [
        # --- 00. Estadísticas Individuales Oso ---
        {
            "name": "Oso PJ (Con Minutos)",
            "expression": "CALCULATE(COUNTROWS(fact_oso_match_logs), fact_oso_match_logs[minutos] > 0)",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Partidos oficiales disputados por Fernando González con minutos jugados.",
        },
        {
            "name": "Oso Titularidades",
            "expression": "CALCULATE(COUNTROWS(fact_oso_match_logs), fact_oso_match_logs[titular] = 1)",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Partidos iniciados en el XI titular por Fernando González.",
        },
        {
            "name": "Oso % Titularidad",
            "expression": "DIVIDE([Oso Titularidades], [Oso PJ (Con Minutos)], BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Porcentaje de partidos jugados en los que inició como titular.",
        },
        {
            "name": "Oso Minutos Jugados",
            "expression": "SUM(fact_oso_match_logs[minutos])",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Total acumulado de minutos disputados en el contexto filtrado.",
        },
        {
            "name": "Oso Minutos / Partido",
            "expression": "DIVIDE([Oso Minutos Jugados], [Oso PJ (Con Minutos)], BLANK())",
            "formatString": "0.0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Promedio de minutos por partido jugado.",
        },
        {
            "name": "Oso Rating FotMob",
            "expression": "AVERAGEX(FILTER(fact_oso_match_logs, NOT(ISBLANK(fact_oso_match_logs[rating]))), fact_oso_match_logs[rating])",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Calificación promedio de rendimiento partido a partido en FotMob.",
        },
        {
            "name": "Oso Tkl + Int / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[tkl_plus_int]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[tkl_plus_int]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Entradas totales más intercepciones por cada 90 minutos con tracking Opta.",
        },
        {
            "name": "Oso Entradas / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[tkl_total]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[tkl_total]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Entradas realizadas por cada 90 minutos.",
        },
        {
            "name": "Oso Intercepciones / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[intercepciones]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[intercepciones]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Intercepciones por cada 90 minutos.",
        },
        {
            "name": "Oso Acciones Defensivas / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[acciones_defensivas]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[acciones_defensivas]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Acciones defensivas totales (entradas, intercepciones, bloqueos, despejes) por 90 min.",
        },
        {
            "name": "Oso Recuperaciones / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[recuperaciones]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[recuperaciones]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Balones recuperados por cada 90 minutos.",
        },
        {
            "name": "Oso Despejes + Bloqueos / 90",
            "expression": "DIVIDE((SUM(fact_oso_match_logs[despejes]) + SUM(fact_oso_match_logs[bloqueos])) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[despejes]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Suma de despejes y bloqueos de remate/pase por cada 90 minutos.",
        },
        {
            "name": "Oso % Duelos Terrestres",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[duelos_terrestres_ganados]), SUM(fact_oso_match_logs[duelos_terrestres_totales]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Efectividad real ponderada en duelos terrestres.",
        },
        {
            "name": "Oso % Duelos Aéreos",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[duelos_aereos_ganados]), SUM(fact_oso_match_logs[duelos_aereos_totales]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Efectividad real ponderada en duelos aéreos.",
        },
        {
            "name": "Oso % Duelos Totales",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[duelos_terrestres_ganados]) + SUM(fact_oso_match_logs[duelos_aereos_ganados]), SUM(fact_oso_match_logs[duelos_terrestres_totales]) + SUM(fact_oso_match_logs[duelos_aereos_totales]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Efectividad combinada en todos los duelos (terrestres + aéreos).",
        },
        {
            "name": "Oso Toques / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[toques]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[toques]))), BLANK())",
            "formatString": "0.0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Volumen de intervenciones con balón por cada 90 minutos.",
        },
        {
            "name": "Oso Pases Completados / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[pases_cmp]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[pases_cmp]))), BLANK())",
            "formatString": "0.0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Pases precisos completados por cada 90 minutos.",
        },
        {
            "name": "Oso % Precisión de Pase",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[pases_cmp]), SUM(fact_oso_match_logs[pases_att]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Precisión global de pase ponderada por pases intentados.",
        },
        {
            "name": "Oso Pases Último Tercio / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[pases_ultimo_tercio]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[pases_ultimo_tercio]))), BLANK())",
            "formatString": "0.0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Pases enviados hacia el último tercio por cada 90 minutos.",
        },
        {
            "name": "Oso % Pase Largo",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[balones_largos_cmp]), SUM(fact_oso_match_logs[balones_largos_att]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Precisión en envíos largos (cambios de frente / juego directo).",
        },
        {
            "name": "Oso Pases Largos Cmp / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[balones_largos_cmp]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[balones_largos_cmp]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Pases largos completados por cada 90 minutos.",
        },
        {
            "name": "Oso Ocasiones Creadas / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[ocasiones_creadas]) * 90, CALCULATE(SUM(fact_oso_match_logs[minutos]), NOT(ISBLANK(fact_oso_match_logs[ocasiones_creadas]))), BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Ocasiones generadas (pases clave) por cada 90 minutos.",
        },
        {
            "name": "Oso Faltas Cometidas / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[faltas_cometidas]) * 90, [Oso Minutos Jugados], BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Infracciones cometidas por cada 90 minutos.",
        },
        {
            "name": "Oso Faltas Recibidas / 90",
            "expression": "DIVIDE(SUM(fact_oso_match_logs[faltas_recibidas]) * 90, [Oso Minutos Jugados], BLANK())",
            "formatString": "0.00",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Faltas recibidas (desahogo bajo presión) por cada 90 minutos.",
        },
        {
            "name": "Oso Tarjetas Amarillas",
            "expression": "SUM(fact_oso_match_logs[amarillas])",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Amonestaciones acumuladas en el contexto filtrado.",
        },
        {
            "name": "Oso Tarjetas Rojas",
            "expression": "SUM(fact_oso_match_logs[rojas])",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Expulsiones acumuladas en el contexto filtrado.",
        },
        {
            "name": "Oso Toques en Zona",
            "expression": "CALCULATE(COUNTROWS(fact_mediocentros_heatmap_coords), fact_mediocentros_heatmap_coords[player_id] = 430764)",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Conteo de toques del Oso González registrados en la zona filtrada.",
        },
        {
            "name": "Oso % Toques en Zona (Matriz)",
            "expression": "DIVIDE([Oso Toques en Zona], CALCULATE([Oso Toques en Zona], ALLSELECTED(fact_mediocentros_heatmap_coords[carril_campo], fact_mediocentros_heatmap_coords[tercio_campo], fact_mediocentros_heatmap_coords[zona_tactica_18], fact_mediocentros_heatmap_coords[zona_termica_54], fact_mediocentros_heatmap_coords[zona_synoptic_15])), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Porcentaje normalizado de toques del Oso en cada cuadrante respecto a su total en la era/torneo filtrado.",
        },
        {
            "name": "Oso Pases Completados (Partido)",
            "expression": "SUM(fact_oso_match_logs[pases_cmp])",
            "formatString": "#,##0",
            "displayFolder": "00. Estadísticas Individuales Oso",
            "description": "Pases precisos completados en valor absoluto (evita distorsiones /90 en suplencias muy cortas).",
        },
        # --- 01. Impacto Colectivo On/Off ---
        {
            "name": "Partidos Jugados",
            "expression": "COUNTROWS(fact_chivas_partidos)",
            "formatString": "#,##0",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Total de partidos oficiales filtrados en el contexto actual.",
        },
        {
            "name": "Puntos por Partido (PPP)",
            "expression": "DIVIDE(SUM(fact_chivas_partidos[puntos]), [Partidos Jugados], BLANK())",
            "formatString": "0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Promedio de puntos sumados por partido (base 3-1-0).",
        },
        {
            "name": "Goles Recibidos / Partido",
            "expression": "DIVIDE(SUM(fact_chivas_partidos[goles_contra]), [Partidos Jugados], BLANK())",
            "formatString": "0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Promedio de goles concedidos por Chivas.",
        },
        {
            "name": "xGA / Partido (Liga MX)",
            "expression": "AVERAGEX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xga_contra]))), fact_chivas_partidos[xga_contra])",
            "formatString": "0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Goles esperados concedidos (xGA) ignorando partidos sin tracking xG.",
        },
        {
            "name": "xG / Partido (Liga MX)",
            "expression": "AVERAGEX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), fact_chivas_partidos[xg_favor])",
            "formatString": "0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Goles esperados generados a favor en Liga MX.",
        },
        {
            "name": "% Porterías a Cero",
            "expression": "DIVIDE(SUM(fact_chivas_partidos[porteria_cero]), [Partidos Jugados], BLANK())",
            "formatString": "0.0%",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Porcentaje de partidos dejando la portería imbatida.",
        },
        {
            "name": "PPP con Oso Titular",
            "expression": 'CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Titular")',
            "formatString": "0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Puntos por partido de Chivas con Fernando González como titular.",
        },
        {
            "name": "PPP Sin Oso (Ausente)",
            "expression": 'CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Ausente")',
            "formatString": "0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Puntos por partido cuando el Oso no tuvo minutos.",
        },
        {
            "name": "Delta PPP (Titular vs Ausente)",
            "expression": "IF(NOT(ISBLANK([PPP con Oso Titular])) && NOT(ISBLANK([PPP Sin Oso (Ausente)])), [PPP con Oso Titular] - [PPP Sin Oso (Ausente)], BLANK())",
            "formatString": "+0.00;-0.00;0.00",
            "displayFolder": "01. Impacto Colectivo On/Off",
            "description": "Diferencial neto en puntos por partido entre iniciar con Oso o sin él.",
        },
        # --- 02. Doble Pivote y Sinergias ---
        {
            "name": "PPP Doble Pivote Oso + Govea",
            "expression": 'CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea")',
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Rendimiento colectivo de Chivas con la dupla titular Oso + Omar Govea.",
        },
        {
            "name": "PPP Oso Pivote Único",
            "expression": 'CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso (Pivote Único)")',
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Rendimiento cuando el Oso inicia sin acompañante natural en base.",
        },
        {
            "name": "Minutos Totales Oso",
            "expression": "SUM(fact_chivas_partidos[oso_minutos])",
            "formatString": "#,##0",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Suma de minutos disputados por Fernando González.",
        },
        {
            "name": "Tkl + Int / 90 (Logs Chivas)",
            "expression": "DIVIDE(SUM(fact_chivas_mediocentros_logs[tkl_plus_int]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())",
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Entradas más intercepciones por 90 min reales entre mediocentros de Chivas.",
        },
        {
            "name": "% Duelos Terrestres Ganados",
            "expression": "DIVIDE(SUM(fact_chivas_mediocentros_logs[duelos_terrestres_ganados]), SUM(fact_chivas_mediocentros_logs[duelos_terrestres_totales]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Porcentaje de duelos terrestres ganados.",
        },
        {
            "name": "% Precisión de Pase (Logs)",
            "expression": "DIVIDE(SUM(fact_chivas_mediocentros_logs[pases_cmp]), SUM(fact_chivas_mediocentros_logs[pases_att]), BLANK())",
            "formatString": "0.0%",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Precisión ponderada de pase por minutos y volumen de pases.",
        },
        {
            "name": "Minutos Jugados (Logs Chivas)",
            "expression": "SUM(fact_chivas_mediocentros_logs[minutos])",
            "formatString": "#,##0",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Minutos totales disputados por cada mediocampista en Liga MX.",
        },
        {
            "name": "Acciones Defensivas / 90 (Logs Chivas)",
            "expression": "DIVIDE(SUM(fact_chivas_mediocentros_logs[acciones_defensivas]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())",
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Acciones defensivas totales por 90 minutos entre mediocentros de Chivas.",
        },
        {
            "name": "Pases Último Tercio / 90 (Logs Chivas)",
            "expression": "DIVIDE(SUM(fact_chivas_mediocentros_logs[pases_ultimo_tercio]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())",
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Pases progresivos al último tercio por 90 minutos entre mediocentros de Chivas.",
        },
        {
            "name": "Ocasiones Creadas / 90 (Logs Chivas)",
            "expression": "DIVIDE(SUM(fact_chivas_mediocentros_logs[ocasiones_creadas]) * 90, SUM(fact_chivas_mediocentros_logs[minutos]), BLANK())",
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Ocasiones de gol generadas por 90 minutos entre mediocentros de Chivas.",
        },
        {
            "name": "Rating Promedio (Logs Chivas)",
            "expression": "AVERAGEX(FILTER(fact_chivas_mediocentros_logs, NOT(ISBLANK(fact_chivas_mediocentros_logs[rating]))), fact_chivas_mediocentros_logs[rating])",
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Calificación FotMob promedio ponderada por partido para mediocentros de Chivas.",
        },
        {
            "name": "Color Barra Pareja Mediocampo",
            "expression": 'SWITCH(SELECTEDVALUE(fact_chivas_partidos[pareja_mediocampo]), "Oso + Omar Govea", "#C8102E", "Sin Oso Titular", "#94A3B8", "#00205B")',
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Regla hexadecimal para formato condicional fx destacando la dupla Oso + Omar Govea.",
        },
        {
            "name": "Color Punto Mediocentro Chivas",
            "expression": 'SWITCH(SELECTEDVALUE(fact_chivas_mediocentros_logs[jugador]), "Fernando ""Oso"" González", "#C8102E", "Omar Govea", "#00205B", "Luis Romo", "#D97706", "#64748B")',
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Regla hexadecimal para formato condicional fx en el cuadrante Intra-Chivas.",
        },
        {
            "name": "Dupla LMX · Índice Ancla",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[indice_ancla_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                ]
            ),
            "formatString": "0.0",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Índice Ancla combinado del doble pivote titular por club en Liga MX, filtrado por la era seleccionada.",
        },
        {
            "name": "Dupla LMX · Pases Precisos / 90",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[pases_precisos_90_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                ]
            ),
            "formatString": "0.0",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Pases precisos por 90 min combinados de los dos pivotes principales de cada club de Liga MX.",
        },
        {
            "name": "Dupla LMX · Tkl + Int / 90",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[tkl_plus_int_90_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                ]
            ),
            "formatString": "0.00",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Entradas más intercepciones por 90 min combinadas del doble pivote por club en Liga MX.",
        },
        {
            "name": "Dupla LMX · % Precisión Pase",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "DIVIDE(CALCULATE(AVERAGE(agg_ligamx_duplas_mediocentros[pases_cmp_pct_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo), 100, BLANK())",
                ]
            ),
            "formatString": "0.0%",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Precisión promedio de pase de la dupla titular de cada club en Liga MX.",
        },
        {
            "name": "Dupla LMX · Minutos Combinados",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "CALCULATE(SUM(agg_ligamx_duplas_mediocentros[minutos_combinados]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                ]
            ),
            "formatString": "#,##0",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Minutos totales sumados entre los dos pivotes principales de cada club en el alcance.",
        },
        {
            "name": "Dupla LMX · Integrantes",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "CALCULATE(SELECTEDVALUE(agg_ligamx_duplas_mediocentros[dupla_nombre]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                ]
            ),
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Nombres completos de los dos pivotes titulares de cada club según la era seleccionada (para Tooltips).",
        },
        {
            "name": "Dupla LMX · Ranking Ancla",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR AlcObjetivo = SWITCH(EraVal, "Era Milito", "Era Milito (Ap25-Ap26)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)", "Global (Ap24-Ap26)")',
                    "RETURN",
                    "CALCULATE(MIN(agg_ligamx_duplas_mediocentros[ranking_ancla_dupla]), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                ]
            ),
            "formatString": "#0",
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Posición del doble pivote en el Ranking Índice Ancla de Liga MX según la era seleccionada (para Tooltips).",
        },
        {
            "name": "Color Dupla Liga MX",
            "expression": "\n".join(
                [
                    "VAR ClubSel = SELECTEDVALUE(agg_ligamx_duplas_mediocentros[club])",
                    "RETURN",
                    "IF(",
                    "    MAX(agg_ligamx_duplas_mediocentros[es_chivas]) = 1,",
                    '    "#C8102E",',
                    '    IF(ClubSel IN { "Toluca", "Monterrey", "CF América", "Cruz Azul", "Tigres" }, "#00205B", "#CBD5E1")',
                    ")",
                ]
            ),
            "displayFolder": "02. Doble Pivote y Sinergias",
            "description": "Jerarquía de color hexadecimal: Chivas en Rojo (#C8102E), rivales Top en Azul Marino (#00205B) y resto de la liga en Gris Pizarra (#CBD5E1).",
        },
        # --- 03. Benchmarking Liga MX e Índice Ancla ---
        {
            "name": "Índice Ancla Oso (Liga MX)",
            "expression": "CALCULATE(AVERAGE(fact_ligamx_mediocentros[indice_ancla_global]), fact_ligamx_mediocentros[es_oso_gonzalez] = 1)",
            "formatString": "0.0",
            "displayFolder": "03. Benchmarking Liga MX",
            "description": "Índice Ancla 50/50 (Trabajo Físico + Equilibrio) del Oso en torneos de Liga MX.",
        },
        {
            "name": "Percentil Tkl+Int Oso (Liga MX)",
            "expression": "CALCULATE(AVERAGE(fact_ligamx_mediocentros[tkl_plus_int_per90_pct_rank]), fact_ligamx_mediocentros[es_oso_gonzalez] = 1)",
            "formatString": "0.0",
            "displayFolder": "03. Benchmarking Liga MX",
            "description": "Percentil promedio del Oso en entradas + intercepciones por 90 min.",
        },
        {
            "name": "Similitud Promedio Top Clones",
            "expression": "CALCULATE(AVERAGE(agg_scouting_similitud_oso[similitud_con_oso_pct]), agg_scouting_similitud_oso[es_oso_gonzalez] = 0, agg_scouting_similitud_oso[similitud_rank] <= 6)",
            "formatString": "0.0",
            "displayFolder": "03. Benchmarking Liga MX",
            "description": "Similitud promedio de los 5 relevos más cercanos al perfil del Oso en Liga MX.",
        },
        {
            "name": "Similitud Promedio Top 5 Mexicanos",
            "expression": "CALCULATE(AVERAGE(agg_scouting_similitud_oso[similitud_con_oso_pct]), agg_scouting_similitud_oso[es_oso_gonzalez] = 0, agg_scouting_similitud_oso[es_elegible_chivas] = 1, agg_scouting_similitud_oso[similitud_rank_mexicanos] <= 6)",
            "formatString": "0.0",
            "displayFolder": "03. Benchmarking Liga MX",
            "description": "Similitud promedio de los 5 mediocentros mexicanos elegibles por Chivas más parecidos al Oso.",
        },
        {
            "name": "Candidatos Mexicanos Sub-23",
            "expression": "CALCULATE(COUNTROWS(agg_scouting_similitud_oso), agg_scouting_similitud_oso[es_elegible_chivas] = 1, agg_scouting_similitud_oso[es_sub23] = 1, agg_scouting_similitud_oso[es_oso_gonzalez] = 0)",
            "formatString": "#,##0",
            "displayFolder": "03. Benchmarking Liga MX",
            "description": "Cantidad de mediocentros mexicanos Sub-23 calificados en Liga MX (>=900 min).",
        },
        # --- 04. Blindaje Espacial y Zona 14 ---
        {
            "name": "Tiros Concedidos en Zona 14",
            "expression": 'CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[es_zona_14] = 1)',
            "formatString": "#,##0",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Disparos rivales originados frente al área (Zona 14).",
        },
        {
            "name": "Tiros Zona 14 / 90 (Con Oso ON)",
            "expression": 'VAR MinOn = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosZ14On = CALCULATE([Tiros Concedidos en Zona 14], fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1) RETURN DIVIDE(TirosZ14On * 90, MinOn, BLANK())',
            "formatString": "0.00",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Tasa de tiros concedidos desde Zona 14 por cada 90 minutos reales del Oso en cancha (partidos con shotmap).",
        },
        {
            "name": "Tiros Zona 14 / 90 (Sin Oso OFF)",
            "expression": 'VAR MinOff = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), 90 - MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosZ14Off = CALCULATE([Tiros Concedidos en Zona 14], fact_chivas_tiros_espacial[oso_en_cancha_flag] = 0) RETURN DIVIDE(TirosZ14Off * 90, MinOff, BLANK())',
            "formatString": "0.00",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Tasa de tiros concedidos desde Zona 14 por cada 90 minutos sin el Oso en cancha (partidos con shotmap).",
        },
        {
            "name": "% Reducción Tiros Zona 14 (ON vs OFF)",
            "expression": "VAR OnRate = [Tiros Zona 14 / 90 (Con Oso ON)] VAR OffRate = [Tiros Zona 14 / 90 (Sin Oso OFF)] RETURN DIVIDE(OnRate - OffRate, OffRate, BLANK())",
            "formatString": "+0.0%;-0.0%;0.0%",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Variación porcentual en volumen de disparos concedidos en Zona 14 con el Oso ON vs OFF.",
        },
        {
            "name": "xGA / 90 (Con Oso ON)",
            "expression": 'VAR MinOn = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), MIN(fact_chivas_partidos[oso_minutos], 90)) VAR XgaOn = CALCULATE(SUM(fact_chivas_tiros_espacial[xg]), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1) RETURN DIVIDE(XgaOn * 90, MinOn, BLANK())',
            "formatString": "0.00",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Goles esperados concedidos (xGA) por cada 90 minutos reales con el Oso en cancha.",
        },
        {
            "name": "xGA / 90 (Sin Oso OFF)",
            "expression": 'VAR MinOff = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), 90 - MIN(fact_chivas_partidos[oso_minutos], 90)) VAR XgaOff = CALCULATE(SUM(fact_chivas_tiros_espacial[xg]), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 0) RETURN DIVIDE(XgaOff * 90, MinOff, BLANK())',
            "formatString": "0.00",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Goles esperados concedidos (xGA) por cada 90 minutos reales sin el Oso en cancha.",
        },
        {
            "name": "Tiros Concedidos / 90 (Con Oso ON)",
            "expression": 'VAR MinOn = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosOn = CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1) RETURN DIVIDE(TirosOn * 90, MinOn, BLANK())',
            "formatString": "0.00",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Total de disparos rivales concedidos por cada 90 minutos reales con el Oso en cancha.",
        },
        {
            "name": "Tiros Concedidos / 90 (Sin Oso OFF)",
            "expression": 'VAR MinOff = SUMX(FILTER(fact_chivas_partidos, NOT(ISBLANK(fact_chivas_partidos[xg_favor]))), 90 - MIN(fact_chivas_partidos[oso_minutos], 90)) VAR TirosOff = CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)", fact_chivas_tiros_espacial[oso_en_cancha_flag] = 0) RETURN DIVIDE(TirosOff * 90, MinOff, BLANK())',
            "formatString": "0.00",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Total de disparos rivales concedidos por cada 90 minutos reales sin el Oso en cancha.",
        },
        {
            "name": "xGA por Tiro Concedido",
            "expression": 'DIVIDE(CALCULATE(SUM(fact_chivas_tiros_espacial[xg]), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)"), CALCULATE(COUNTROWS(fact_chivas_tiros_espacial), fact_chivas_tiros_espacial[tipo_tiro] = "Concedido (Rival)"), BLANK())',
            "formatString": "0.000",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Peligrosidad promedio (xG) por disparo concedido al rival.",
        },
        {
            "name": "Altura Promedio en Cancha (m)",
            "expression": "AVERAGE(fact_mediocentros_heatmap_coords[x])",
            "formatString": "0.0",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Centroide longitudinal promedio (0-105m) de los toques filtrados.",
        },
        {
            "name": "Centroide X Mediocentro (m)",
            "expression": "AVERAGE(fact_mediocentros_heatmap_coords[x])",
            "formatString": "0.0",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Posición longitudinal promedio (0-105m) de cada mediocampista para graficar escalonamiento en cancha.",
        },
        {
            "name": "Centroide Y Mediocentro (m)",
            "expression": "AVERAGE(fact_mediocentros_heatmap_coords[y])",
            "formatString": "0.0",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Posición transversal promedio (0-68m) de cada mediocampista para graficar amplitud en cancha.",
        },
        {
            "name": "Toques Mediocentro (Mapa)",
            "expression": "COUNTROWS(fact_mediocentros_heatmap_coords)",
            "formatString": "#,##0",
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Volumen total de toques con balón para dimensionar el tamaño del punto en el mapa posicional.",
        },
        {
            "name": "Color Mediocentro Mapa",
            "expression": 'SWITCH(SELECTEDVALUE(fact_mediocentros_heatmap_coords[jugador]), "Fernando ""Oso"" González", "#C8102E", "Omar Govea", "#00205B", "Luis Romo", "#D97706", "#64748B")',
            "displayFolder": "04. Blindaje Espacial y Zona 14",
            "description": "Regla hexadecimal para distinguir al Oso (Rojo), Govea (Azul) y Romo (Amarillo) sobre la cancha.",
        },
        # --- 05. Visuales SVG Nativos & Tarjeta Scout ---
        {
            "name": "SVG Tarjeta Scout Oso",
            "expression": 'VAR Nombre = SELECTEDVALUE(dim_oso_scout_card[jugador], "Fernando ""Oso"" González") VAR Dorsal = SELECTEDVALUE(dim_oso_scout_card[dorsal], "#28") VAR Arq = SELECTEDVALUE(dim_oso_scout_card[arquetipo_tactico], "Ancla Puro") VAR IndiceM = FORMAT(SELECTEDVALUE(dim_oso_scout_card[indice_ancla_milito], 66.4), "0.0") VAR RankM = SELECTEDVALUE(dim_oso_scout_card[ranking_ancla_milito], 14) VAR Edad = SELECTEDVALUE(dim_oso_scout_card[edad], 32) VAR Est = SELECTEDVALUE(dim_oso_scout_card[estatura_cm], 175) RETURN "data:image/svg+xml;utf8," & "<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 320 180\'>" & "<rect width=\'320\' height=\'180\' rx=\'12\' fill=\'#0F172A\' stroke=\'#334155\'/>" & "<text x=\'16\' y=\'28\' fill=\'#F8FAFC\' font-family=\'Segoe UI\' font-size=\'15\' font-weight=\'bold\'>" & Nombre & " " & Dorsal & "</text>" & "<text x=\'16\' y=\'48\' fill=\'#38BDF8\' font-family=\'Segoe UI\' font-size=\'11\'>Perfil: " & Arq & " | " & Edad & " años · " & Est & " cm</text>" & "<rect x=\'16\' y=\'64\' width=\'136\' height=\'52\' rx=\'8\' fill=\'#1E293B\'/>" & "<text x=\'26\' y=\'84\' fill=\'#94A3B8\' font-family=\'Segoe UI\' font-size=\'10\'>ÍNDICE ANCLA (MILITO)</text>" & "<text x=\'26\' y=\'106\' fill=\'#FACC15\' font-family=\'Segoe UI\' font-size=\'18\' font-weight=\'bold\'>" & IndiceM & " (#" & RankM & " LMX)</text>" & "<rect x=\'164\' y=\'64\' width=\'140\' height=\'52\' rx=\'8\' fill=\'#1E293B\'/>" & "<text x=\'174\' y=\'84\' fill=\'#94A3B8\' font-family=\'Segoe UI\' font-size=\'10\'>PPP OSO + GOVEA</text>" & "<text x=\'174\' y=\'106\' fill=\'#34D399\' font-family=\'Segoe UI\' font-size=\'18\' font-weight=\'bold\'>" & FORMAT([PPP Doble Pivote Oso + Govea], "0.00") & "</text>" & "<text x=\'16\' y=\'146\' fill=\'#CBD5E1\' font-family=\'Segoe UI\' font-size=\'10\'>Blindaje Zona 14: -16.6% tiros | Dispersión: 24.6 m</text>" & "<text x=\'16\' y=\'164\' fill=\'#FB7185\' font-family=\'Segoe UI\' font-size=\'10\'>Foco de mejora: Pase largo (47.0%, P7.8)</text>" & "</svg>"',
            "dataCategory": "ImageUrl",
            "displayFolder": "05. Visuales SVG Nativos",
            "description": "Tarjeta ejecutiva SVG para incrustar en visual de Imagen/Tabla del panel Scout.",
        },
        {
            "name": "SVG Barra Indice Ancla",
            "expression": 'VAR Val = COALESCE(AVERAGE(agg_ligamx_top_mediocentros[indice_ancla_global]), 0) VAR W = ROUND(Val * 1.4, 0) VAR Col = IF(MAX(agg_ligamx_top_mediocentros[es_oso_gonzalez]) = 1, "#EF4444", "#38BDF8") RETURN "data:image/svg+xml;utf8," & "<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 185 22\'>" & "<rect x=\'0\' y=\'4\' width=\'140\' height=\'14\' rx=\'4\' fill=\'#1E293B\'/>" & "<rect x=\'0\' y=\'4\' width=\'" & W & "\' height=\'14\' rx=\'4\' fill=\'" & Col & "\'/>" & "<text x=\'146\' y=\'15\' fill=\'#E2E8F0\' font-family=\'Segoe UI\' font-size=\'11\' font-weight=\'bold\'>" & FORMAT(Val, "0.0") & "</text>" & "</svg>"',
            "dataCategory": "ImageUrl",
            "displayFolder": "05. Visuales SVG Nativos",
            "description": "Barra horizontal SVG por jugador para la tabla ranking Top 77 Liga MX.",
        },
        {
            "name": "SVG Mapa Calor Cancha Oso",
            "expression": "\n".join(
                [
                    "VAR TotalToques = [Oso Toques en Zona]",
                    "VAR BaseZonas =",
                    "    ADDCOLUMNS(",
                    "        SUMMARIZE(",
                    "            FILTER(",
                    "                fact_mediocentros_heatmap_coords,",
                    "                fact_mediocentros_heatmap_coords[player_id] = 430764",
                    "            ),",
                    "            fact_mediocentros_heatmap_coords[zona_tactica_18]",
                    "        ),",
                    '        "@Cnt", CALCULATE(COUNTROWS(fact_mediocentros_heatmap_coords), fact_mediocentros_heatmap_coords[player_id] = 430764),',
                    '        "@ColX", VALUE(MID(fact_mediocentros_heatmap_coords[zona_tactica_18], 2, 1)),',
                    '        "@RowY", VALUE(MID(fact_mediocentros_heatmap_coords[zona_tactica_18], 4, 1))',
                    "    )",
                    "VAR MaxCnt = COALESCE(MAXX(BaseZonas, [@Cnt]), 1)",
                    "VAR RectsSvg =",
                    "    CONCATENATEX(",
                    "        BaseZonas,",
                    "        VAR Ratio = MIN(1, MAX(0, DIVIDE([@Cnt], MaxCnt, 0)))",
                    '        VAR PctTxt = SUBSTITUTE(FORMAT(DIVIDE([@Cnt], TotalToques, 0) * 100, "0.0"), ",", ".") & "%25"',
                    "        VAR R = MIN(255, MAX(0, IF(Ratio <= 0.33, INT(239 + (250 - 239) * (Ratio / 0.33)), IF(Ratio <= 0.66, INT(250 + (249 - 250) * ((Ratio - 0.33) / 0.33)), INT(249 + (200 - 249) * ((Ratio - 0.66) / 0.34))))))",
                    "        VAR G = MIN(255, MAX(0, IF(Ratio <= 0.33, INT(246 + (204 - 246) * (Ratio / 0.33)), IF(Ratio <= 0.66, INT(204 + (115 - 204) * ((Ratio - 0.33) / 0.33)), INT(115 + (16 - 115) * ((Ratio - 0.66) / 0.34))))))",
                    "        VAR B = MIN(255, MAX(0, IF(Ratio <= 0.33, INT(255 + (21 - 255) * (Ratio / 0.33)), IF(Ratio <= 0.66, INT(21 + (22 - 21) * ((Ratio - 0.33) / 0.33)), INT(22 + (46 - 22) * ((Ratio - 0.66) / 0.34))))))",
                    "        VAR X0 = ([@ColX] - 1) * 17.5",
                    "        VAR Y0 = IF([@RowY] = 1, 0, IF([@RowY] = 2, 22.67, 45.33))",
                    "        VAR H = IF([@RowY] = 2, 22.66, 22.67)",
                    '        VAR X0Txt = SUBSTITUTE(FORMAT(X0, "0.00"), ",", ".")',
                    '        VAR Y0Txt = SUBSTITUTE(FORMAT(Y0, "0.00"), ",", ".")',
                    '        VAR HTxt = SUBSTITUTE(FORMAT(H, "0.00"), ",", ".")',
                    '        VAR XMidTxt = SUBSTITUTE(FORMAT(X0 + 8.75, "0.00"), ",", ".")',
                    '        VAR YMidTxt = SUBSTITUTE(FORMAT(Y0 + H / 2 + 1.3, "0.00"), ",", ".")',
                    '        VAR TxtCol = IF(Ratio >= 0.68, "rgb(255,255,255)", "rgb(0,32,91)")',
                    '        VAR FillCol = "rgb(" & R & "," & G & "," & B & ")"',
                    "        RETURN",
                    '            "<rect x=\'" & X0Txt & "\' y=\'" & Y0Txt & "\' width=\'17.5\' height=\'" & HTxt & "\' fill=\'" & FillCol & "\' stroke=\'rgb(203,213,225)\' stroke-width=\'0.14\'/>"',
                    '            & "<text x=\'" & XMidTxt & "\' y=\'" & YMidTxt & "\' fill=\'" & TxtCol & "\' font-family=\'Segoe UI\' font-size=\'3.5\' font-weight=\'bold\' text-anchor=\'middle\'>" & PctTxt & "</text>",',
                    '        ""',
                    "    )",
                    "VAR PitchLines =",
                    '    "<g fill=\'none\' stroke=\'rgb(0,32,91)\' stroke-width=\'0.32\' stroke-opacity=\'0.88\'>"',
                    '    & "<rect x=\'0.16\' y=\'0.16\' width=\'104.68\' height=\'67.68\'/>"',
                    '    & "<line x1=\'52.5\' y1=\'0.16\' x2=\'52.5\' y2=\'67.84\'/>"',
                    '    & "<circle cx=\'52.5\' cy=\'34\' r=\'9.15\'/>"',
                    '    & "<rect x=\'0.16\' y=\'13.84\' width=\'16.34\' height=\'40.32\'/>"',
                    '    & "<rect x=\'0.16\' y=\'24.84\' width=\'5.34\' height=\'18.32\'/>"',
                    '    & "<rect x=\'88.5\' y=\'13.84\' width=\'16.34\' height=\'40.32\'/>"',
                    '    & "<rect x=\'99.5\' y=\'24.84\' width=\'5.34\' height=\'18.32\'/>"',
                    '    & "<path d=\'M 16.50 26.69 A 9.15 9.15 0 0 1 16.50 41.31\'/>"',
                    '    & "<path d=\'M 88.50 26.69 A 9.15 9.15 0 0 0 88.50 41.31\'/>"',
                    '    & "</g>"',
                    '    & "<circle cx=\'52.5\' cy=\'34\' r=\'0.45\' fill=\'rgb(0,32,91)\'/>"',
                    '    & "<circle cx=\'11\' cy=\'34\' r=\'0.4\' fill=\'rgb(0,32,91)\'/>"',
                    '    & "<circle cx=\'94\' cy=\'34\' r=\'0.4\' fill=\'rgb(0,32,91)\'/>"',
                    "RETURN",
                    "    IF(",
                    "        ISBLANK(TotalToques) || TotalToques = 0,",
                    "        BLANK(),",
                    '        "data:image/svg+xml;utf8,"',
                    '        & "<svg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 105 68\'>"',
                    '        & "<rect x=\'0\' y=\'0\' width=\'105\' height=\'68\' fill=\'rgb(248,250,252)\'/>"',
                    "        & RectsSvg",
                    "        & PitchLines",
                    '        & "</svg>"',
                    "    )",
                ]
            ),
            "dataCategory": "ImageUrl",
            "displayFolder": "05. Visuales SVG Nativos",
            "description": "Cancha completa SVG dinámica (18 zonas con degradado térmico y porcentaje) sin límite de puntos ni licencias externas.",
        },
        # --- 06. Ficha Dinámica Oso ---
        {
            "name": "Ficha Subtitulo Contexto",
            "expression": "\n".join(
                [
                    'VAR EraTxt = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global (Ap24–Ap26)")',
                    'VAR TornTxt = IF(HASONEVALUE(dim_competencias[torneo_nombre]), SELECTEDVALUE(dim_competencias[torneo_nombre]), "Liga MX")',
                    "VAR Pj = COALESCE([Oso PJ (Con Minutos)], 0)",
                    "VAR Tit = COALESCE([Oso Titularidades], 0)",
                    "VAR Mins = COALESCE([Oso Minutos Jugados], 0)",
                    "RETURN",
                    "IF(",
                    "    Pj = 0,",
                    '    EraTxt & " · " & TornTxt & UNICHAR(10) & "0 partidos en esta selección.",',
                    '    EraTxt & " · " & TornTxt & UNICHAR(10) & Pj & " PJ (" & Tit & " tit.) · " & FORMAT(Mins, "#,##0") & " min"',
                    ")",
                ]
            ),
            "displayFolder": "06. Ficha Dinámica Oso",
            "description": "Encabezado dinámico con la era, torneo de Liga MX, partidos y minutos activos del Oso.",
        },
        {
            "name": "Ficha Fortalezas Dinamicas",
            "expression": "\n".join(
                [
                    "VAR Pj = COALESCE([Oso PJ (Con Minutos)], 0)",
                    'VAR Pases90 = FORMAT([Oso Pases Completados / 90], "0.0")',
                    'VAR PctPase = FORMAT([Oso % Precisión de Pase], "0.0%")',
                    'VAR Ent90 = FORMAT([Oso Entradas / 90], "0.00")',
                    'VAR Int90 = FORMAT([Oso Intercepciones / 90], "0.00")',
                    'VAR AccDef = FORMAT([Oso Acciones Defensivas / 90], "0.00")',
                    'VAR Duelos = FORMAT([Oso % Duelos Totales], "0.0%")',
                    "VAR Nl = UNICHAR(10)",
                    "RETURN",
                    "IF(",
                    "    Pj = 0,",
                    '    "Sin registros en esta selección.",',
                    '    "• Pases Precisos/90: " & Pases90 & " (" & PctPase & ")" & Nl &',
                    '    "• Entradas/90: " & Ent90 & " · Interc./90: " & Int90 & Nl &',
                    '    "• Acc. Defensivas/90: " & AccDef & Nl &',
                    '    "• Duelos Totales: " & Duelos',
                    ")",
                ]
            ),
            "displayFolder": "06. Ficha Dinámica Oso",
            "description": "Bloque dinámico de fortalezas del Oso ajustado al filtro actual de era y competencia.",
        },
        {
            "name": "Ficha Debilidades Dinamicas",
            "expression": "\n".join(
                [
                    "VAR Pj = COALESCE([Oso PJ (Con Minutos)], 0)",
                    "VAR LargoVal = [Oso % Pase Largo]",
                    'VAR Faltas90 = FORMAT([Oso Faltas Cometidas / 90], "0.00")',
                    'VAR Amar = FORMAT(COALESCE([Oso Tarjetas Amarillas], 0), "0")',
                    'VAR Roj = FORMAT(COALESCE([Oso Tarjetas Rojas], 0), "0")',
                    'VAR Ocas90 = FORMAT(COALESCE([Oso Ocasiones Creadas / 90], 0), "0.00")',
                    "VAR Nl = UNICHAR(10)",
                    "RETURN",
                    "IF(",
                    "    Pj = 0,",
                    '    "—",',
                    '    IF(ISBLANK(LargoVal), "• % Pase Largo: N/D", "• % Pase Largo: " & FORMAT(LargoVal, "0.0%")) & Nl &',
                    '    "• Faltas/90: " & Faltas90 & " (" & Amar & " TA · " & Roj & " TR)" & Nl &',
                    '    "• Ocasiones Creadas/90: " & Ocas90',
                    ")",
                ]
            ),
            "displayFolder": "06. Ficha Dinámica Oso",
            "description": "Bloque dinámico de áreas de mejora, pase largo y disciplina del Oso.",
        },
        {
            "name": "Ficha Indice Dinamico",
            "expression": "\n".join(
                [
                    "VAR Pj = COALESCE([Oso PJ (Con Minutos)], 0)",
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    "VAR AlcObjetivo =",
                    "    SWITCH(",
                    "        EraVal,",
                    '        "Era Milito", "Era Milito (Ap25-Ap26)",',
                    '        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",',
                    '        "Global (Ap24-Ap26)"',
                    "    )",
                    "VAR IndVal = CALCULATE(MAX(agg_ligamx_top_mediocentros[indice_ancla_global]), REMOVEFILTERS(agg_ligamx_top_mediocentros), agg_ligamx_top_mediocentros[alcance] = AlcObjetivo, agg_ligamx_top_mediocentros[es_oso_gonzalez] = 1)",
                    "VAR RankVal = CALCULATE(MIN(agg_ligamx_top_mediocentros[ranking_ancla]), REMOVEFILTERS(agg_ligamx_top_mediocentros), agg_ligamx_top_mediocentros[alcance] = AlcObjetivo, agg_ligamx_top_mediocentros[es_oso_gonzalez] = 1)",
                    "VAR UnivVal = CALCULATE(COUNTROWS(agg_ligamx_top_mediocentros), REMOVEFILTERS(agg_ligamx_top_mediocentros), agg_ligamx_top_mediocentros[alcance] = AlcObjetivo)",
                    'VAR EtqEra = SWITCH(EraVal, "Era Milito", "Era Milito", "Pre-Milito", "Pre-Milito", "Global LMX")',
                    "RETURN",
                    "IF(",
                    "    Pj = 0 || ISBLANK(IndVal),",
                    '    "Sin datos calificados en esta selección.",',
                    '    FORMAT(IndVal, "0.0") & " / 100 · #" & FORMAT(RankVal, "0") & " de " & FORMAT(UnivVal, "0") & " LMX (" & EtqEra & ")"',
                    ")",
                ]
            ),
            "displayFolder": "06. Ficha Dinámica Oso",
            "description": "Calificación y ranking dinámico del Índice Ancla del Oso en Liga MX según la era seleccionada.",
        },
        {
            "name": "Ficha Completa Dinamica",
            "expression": "\n".join(
                [
                    "[Ficha Subtitulo Contexto]",
                    '& UNICHAR(10) & UNICHAR(10) & "FORTALEZAS" & UNICHAR(10) & [Ficha Fortalezas Dinamicas]',
                    '& UNICHAR(10) & UNICHAR(10) & "ÁREAS DE ATENCIÓN" & UNICHAR(10) & [Ficha Debilidades Dinamicas]',
                    '& UNICHAR(10) & UNICHAR(10) & "ÍNDICE ANCLA" & UNICHAR(10) & [Ficha Indice Dinamico]',
                ]
            ),
            "displayFolder": "06. Ficha Dinámica Oso",
            "description": "Ficha scout integral en un solo texto dinámico multilínea.",
        },
        # --- 07. Gráfico de Radar ---
        {
            "name": "Radar Percentil (0-100)",
            "expression": "AVERAGE(fact_radar_mediocentros[percentil_0_100])",
            "formatString": "0.0",
            "displayFolder": "07. Gráfico de Radar",
            "description": "Percentil normalizado (0 a 100) del jugador respecto a mediocentros de Liga MX.",
        },
        {
            "name": "Radar Valor Real (Tooltip)",
            "expression": "AVERAGE(fact_radar_mediocentros[valor_real])",
            "formatString": "0.00",
            "displayFolder": "07. Gráfico de Radar",
            "description": "Valor real en unidades /90 o % para mostrar en el Tooltip del Gráfico de Radar.",
        },
        {
            "name": "Radar · Oso González",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    "VAR AlcObjetivo =",
                    "    SWITCH(",
                    "        EraVal,",
                    '        "Era Milito", "Era Milito (Ap25-Ap26)",',
                    '        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",',
                    '        "Global (Ap24-Ap26)"',
                    "    )",
                    "RETURN",
                    "IF(",
                    "    HASONEVALUE(fact_radar_mediocentros[eje_radar]),",
                    "    VAR EjeSel = SELECTEDVALUE(fact_radar_mediocentros[eje_radar])",
                    "    RETURN",
                    "    CALCULATE(",
                    "        AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "        ALL(fact_radar_mediocentros),",
                    "        fact_radar_mediocentros[eje_radar] = EjeSel,",
                    "        fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "        fact_radar_mediocentros[es_oso_gonzalez] = 1",
                    "    ),",
                    "    CALCULATE(",
                    "        AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "        ALL(fact_radar_mediocentros),",
                    "        fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "        fact_radar_mediocentros[es_oso_gonzalez] = 1",
                    "    )",
                    ")",
                ]
            ),
            "formatString": "0.0",
            "displayFolder": "07. Gráfico de Radar",
            "description": "Serie fija del Oso González (percentil 0-100 por eje) reactiva a la era e inmune al slicer de jugador comparado.",
        },
        {
            "name": "Radar · Mediana Top 50 Liga MX",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    "VAR AlcObjetivo =",
                    "    SWITCH(",
                    "        EraVal,",
                    '        "Era Milito", "Era Milito (Ap25-Ap26)",',
                    '        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",',
                    '        "Global (Ap24-Ap26)"',
                    "    )",
                    "RETURN",
                    "IF(",
                    "    HASONEVALUE(fact_radar_mediocentros[eje_radar]),",
                    "    VAR EjeSel = SELECTEDVALUE(fact_radar_mediocentros[eje_radar])",
                    "    RETURN",
                    "    CALCULATE(",
                    "        AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "        ALL(fact_radar_mediocentros),",
                    "        fact_radar_mediocentros[eje_radar] = EjeSel,",
                    "        fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "        fact_radar_mediocentros[player_id] = 0",
                    "    ),",
                    "    CALCULATE(",
                    "        AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "        ALL(fact_radar_mediocentros),",
                    "        fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "        fact_radar_mediocentros[player_id] = 0",
                    "    )",
                    ")",
                ]
            ),
            "formatString": "0.0",
            "displayFolder": "07. Gráfico de Radar",
            "description": "Serie de referencia Mediana Top 50 Liga MX (player_id = 0) reactiva a la era seleccionada.",
        },
        {
            "name": "Radar · Élite Top 5 Liga MX",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    "VAR AlcObjetivo =",
                    "    SWITCH(",
                    "        EraVal,",
                    '        "Era Milito", "Era Milito (Ap25-Ap26)",',
                    '        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",',
                    '        "Global (Ap24-Ap26)"',
                    "    )",
                    "RETURN",
                    "IF(",
                    "    HASONEVALUE(fact_radar_mediocentros[eje_radar]),",
                    "    VAR EjeSel = SELECTEDVALUE(fact_radar_mediocentros[eje_radar])",
                    "    RETURN",
                    "    CALCULATE(",
                    "        AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "        ALL(fact_radar_mediocentros),",
                    "        fact_radar_mediocentros[eje_radar] = EjeSel,",
                    "        fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "        fact_radar_mediocentros[player_id] = -1",
                    "    ),",
                    "    CALCULATE(",
                    "        AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "        ALL(fact_radar_mediocentros),",
                    "        fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "        fact_radar_mediocentros[player_id] = -1",
                    "    )",
                    ")",
                ]
            ),
            "formatString": "0.0",
            "displayFolder": "07. Gráfico de Radar",
            "description": "Serie de referencia promedio Élite Top 5 Ancla Liga MX (player_id = -1) reactiva a la era.",
        },
        {
            "name": "Radar · Jugador Comparado",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    "VAR AlcObjetivo =",
                    "    SWITCH(",
                    "        EraVal,",
                    '        "Era Milito", "Era Milito (Ap25-Ap26)",',
                    '        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",',
                    '        "Global (Ap24-Ap26)"',
                    "    )",
                    'VAR DefaultJug = IF(EraVal = "Pre-Milito", "Érick Gutiérrez", "Omar Govea")',
                    "VAR JugSel = IF(HASONEVALUE(fact_radar_mediocentros[jugador]), SELECTEDVALUE(fact_radar_mediocentros[jugador]), DefaultJug)",
                    "RETURN",
                    "IF(",
                    "    HASONEVALUE(fact_radar_mediocentros[eje_radar]),",
                    "    VAR EjeSel = SELECTEDVALUE(fact_radar_mediocentros[eje_radar])",
                    "    VAR ValEra =",
                    "        CALCULATE(",
                    "            AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "            ALL(fact_radar_mediocentros),",
                    "            fact_radar_mediocentros[eje_radar] = EjeSel,",
                    "            fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "            fact_radar_mediocentros[jugador] = JugSel",
                    "        )",
                    "    VAR ValGlobal =",
                    "        CALCULATE(",
                    "            AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "            ALL(fact_radar_mediocentros),",
                    "            fact_radar_mediocentros[eje_radar] = EjeSel,",
                    '            fact_radar_mediocentros[alcance] = "Global (Ap24-Ap26)",',
                    "            fact_radar_mediocentros[jugador] = JugSel",
                    "        )",
                    "    VAR ValAny =",
                    "        CALCULATE(",
                    "            AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "            ALL(fact_radar_mediocentros),",
                    "            fact_radar_mediocentros[eje_radar] = EjeSel,",
                    "            fact_radar_mediocentros[jugador] = JugSel",
                    "        )",
                    "    RETURN",
                    "    COALESCE(ValEra, ValGlobal, ValAny),",
                    "    VAR AvgEra =",
                    "        CALCULATE(",
                    "            AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "            ALL(fact_radar_mediocentros),",
                    "            fact_radar_mediocentros[alcance] = AlcObjetivo,",
                    "            fact_radar_mediocentros[jugador] = JugSel",
                    "        )",
                    "    VAR AvgGlobal =",
                    "        CALCULATE(",
                    "            AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "            ALL(fact_radar_mediocentros),",
                    '            fact_radar_mediocentros[alcance] = "Global (Ap24-Ap26)",',
                    "            fact_radar_mediocentros[jugador] = JugSel",
                    "        )",
                    "    VAR AvgAny =",
                    "        CALCULATE(",
                    "            AVERAGE(fact_radar_mediocentros[percentil_0_100]),",
                    "            ALL(fact_radar_mediocentros),",
                    "            fact_radar_mediocentros[jugador] = JugSel",
                    "        )",
                    "    RETURN",
                    "    COALESCE(AvgEra, AvgGlobal, AvgAny)",
                    ")",
                ]
            ),
            "formatString": "0.0",
            "displayFolder": "07. Gráfico de Radar",
            "description": "Serie del mediocentro seleccionado en el slicer (default Omar Govea en Era Milito/Global y Érick Gutiérrez en Pre-Milito), con respaldo automático entre alcances.",
        },
        {
            "name": "Radar · Subtitulo Comparacion",
            "expression": "\n".join(
                [
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR DefaultJug = IF(EraVal = "Pre-Milito", "Érick Gutiérrez", "Omar Govea")',
                    "VAR JugSel = IF(HASONEVALUE(fact_radar_mediocentros[jugador]), SELECTEDVALUE(fact_radar_mediocentros[jugador]), DefaultJug)",
                    'VAR EraSel = SWITCH(EraVal, "Era Milito", "Era Milito", "Pre-Milito", "Pre-Milito", "Global Liga MX")',
                    "RETURN",
                    '"Oso González vs. Mediana Top 50 vs. " & JugSel & " · " & EraSel & " (Percentil 0–100)"',
                ]
            ),
            "displayFolder": "07. Gráfico de Radar",
            "description": "Subtítulo dinámico para el título del Gráfico de Radar reflejando la era y jugador comparado.",
        },
        # --- 08. Ficha Colectiva Panel 2 ---
        {
            "name": "P2 Subtitulo Colectivo",
            "expression": "\n".join(
                [
                    'VAR EraTxt = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global (Ap24–Ap26)")',
                    "VAR PjTot = COALESCE([Partidos Jugados], 0)",
                    'VAR PjTit = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular"), 0)',
                    "RETURN",
                    'EraTxt & " · Liga MX" & UNICHAR(10) & PjTot & " PJ (" & PjTit & " con Oso titular)"',
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Encabezado dinámico de la barra lateral del Panel 2 con era y muestra de partidos.",
        },
        {
            "name": "P2 Bloque Impacto OnOff",
            "expression": "\n".join(
                [
                    "VAR Nl = UNICHAR(10)",
                    'VAR PjTit = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular"), 0)',
                    'VAR PjAus = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Ausente"), 0)',
                    'VAR PjSup = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Suplente"), 0)',
                    "VAR PppTit = [PPP con Oso Titular]",
                    "VAR PppAus = [PPP Sin Oso (Ausente)]",
                    'VAR PppSup = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Suplente")',
                    "VAR DiffPpp = PppTit - PppAus",
                    'VAR CsTit = CALCULATE([% Porterías a Cero], fact_chivas_partidos[oso_estatus] = "Titular")',
                    'VAR CsAus = CALCULATE([% Porterías a Cero], fact_chivas_partidos[oso_estatus] = "Ausente")',
                    "RETURN",
                    '"• Titular (" & PjTit & " PJ): " & FORMAT(PppTit, "0.00") & " PPP · " & FORMAT(CsTit, "0.0%") & " CS" & Nl &',
                    '"• Ausente (" & PjAus & " PJ): " & FORMAT(PppAus, "0.00") & " PPP · " & FORMAT(CsAus, "0.0%") & " CS" & Nl &',
                    '"• Diferencial Neto: " & FORMAT(DiffPpp, "+0.00;-0.00;0.00") & " PPP" & Nl &',
                    '"• Suplente (" & PjSup & " PJ): " & FORMAT(PppSup, "0.00") & " PPP (cierre)"',
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Bloque dinámico On/Off colectivo de Chivas (4 líneas compactas alineadas al formato del Panel 1).",
        },
        {
            "name": "P2 Bloque Doble Pivote",
            "expression": "\n".join(
                [
                    "VAR Nl = UNICHAR(10)",
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR ParejaTop = IF(EraVal = "Pre-Milito", "Oso + Érick Gutiérrez", "Oso + Omar Govea")',
                    'VAR ParejaCorta = IF(EraVal = "Pre-Milito", "Oso + Guti", "Oso + Govea")',
                    'VAR SocioNom = IF(EraVal = "Pre-Milito", "Érick Gutiérrez", "Omar Govea")',
                    'VAR SocioCorto = IF(EraVal = "Pre-Milito", "Guti", "Govea")',
                    "VAR PjPar = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = ParejaTop), 0)",
                    "VAR PppPar = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = ParejaTop)",
                    'VAR OsoDef = CALCULATE([Acciones Defensivas / 90 (Logs Chivas)], fact_chivas_mediocentros_logs[jugador] = "Fernando ""Oso"" González")',
                    "VAR SocioDef = CALCULATE([Acciones Defensivas / 90 (Logs Chivas)], fact_chivas_mediocentros_logs[jugador] = SocioNom)",
                    "VAR SocioPase = CALCULATE([% Precisión de Pase (Logs)], fact_chivas_mediocentros_logs[jugador] = SocioNom)",
                    "RETURN",
                    '"• " & ParejaCorta & ": " & FORMAT(PppPar, "0.00") & " PPP (" & PjPar & " PJ)" & Nl &',
                    '"• Oso ancla: " & FORMAT(OsoDef, "0.00") & " Acc.Def/90" & Nl &',
                    '"• " & SocioCorto & ": " & FORMAT(SocioPase, "0.0%") & " pase · " & FORMAT(SocioDef, "0.00") & " Def/90"',
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Bloque dinámico de sinergia del doble pivote y división del trabajo en Chivas (3 líneas compactas).",
        },
        {
            "name": "P2 Bloque Blindaje Zona 14",
            "expression": "\n".join(
                [
                    "VAR Z14On = [Tiros Zona 14 / 90 (Con Oso ON)]",
                    "VAR Z14Off = [Tiros Zona 14 / 90 (Sin Oso OFF)]",
                    "VAR RedPct = [% Reducción Tiros Zona 14 (ON vs OFF)]",
                    "RETURN",
                    'FORMAT(RedPct, "+0.0%;-0.0%;0.0%") & " tiros Z14 · " & FORMAT(Z14On, "0.00") & " vs " & FORMAT(Z14Off, "0.00") & "/90"',
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Línea única dinámica de cierre del blindaje en Zona 14 equivalente al Índice Ancla del Panel 1.",
        },
        {
            "name": "P2 Bloque Duos Chivas",
            "expression": "\n".join(
                [
                    "VAR Nl = UNICHAR(10)",
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    'VAR PjGov = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea"), 0)',
                    'VAR PppGov = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Omar Govea")',
                    'VAR PjOtros = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular", fact_chivas_partidos[pareja_mediocampo] <> "Oso + Omar Govea"), 0)',
                    'VAR PppOtros = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[oso_estatus] = "Titular", fact_chivas_partidos[pareja_mediocampo] <> "Oso + Omar Govea")',
                    'VAR PjRomo = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Luis Romo"), 0)',
                    'VAR PppRomo = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Luis Romo")',
                    "VAR DiffGov = PppGov - PppOtros",
                    'VAR PjGut = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Érick Gutiérrez"), 0)',
                    'VAR PppGut = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Érick Gutiérrez")',
                    'VAR PjBel = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[pareja_mediocampo] = "Oso + Fernando Beltrán"), 0)',
                    'VAR PppBel = CALCULATE([Puntos por Partido (PPP)], fact_chivas_partidos[pareja_mediocampo] = "Oso + Fernando Beltrán")',
                    'VAR PjTit = COALESCE(CALCULATE(COUNTROWS(fact_chivas_partidos), fact_chivas_partidos[oso_estatus] = "Titular"), 0)',
                    "VAR PppTit = [PPP con Oso Titular]",
                    "RETURN",
                    "IF(",
                    '    EraVal = "Pre-Milito",',
                    '    "• Oso + Guti (" & PjGut & " PJ): " & FORMAT(PppGut, "0.00") & " PPP" & Nl &',
                    '    "• Oso + Beltrán (" & PjBel & " PJ): " & FORMAT(PppBel, "0.00") & " PPP" & Nl &',
                    '    "• Oso + Govea (" & PjGov & " PJ): " & FORMAT(PppGov, "0.00") & " PPP" & Nl &',
                    '    "• Base Oso Titular (" & PjTit & " PJ): " & FORMAT(PppTit, "0.00") & " PPP",',
                    '    "• Oso + Govea (" & PjGov & " PJ): " & FORMAT(PppGov, "0.00") & " PPP" & Nl &',
                    '    "• Otros socios (" & PjOtros & " PJ): " & FORMAT(PppOtros, "0.00") & " PPP" & Nl &',
                    '    "• Oso + Romo (" & PjRomo & " PJ): " & FORMAT(PppRomo, "0.00") & " PPP" & Nl &',
                    '    "• Ventaja Govea: " & FORMAT(DiffGov, "+0.00;-0.00;0.00") & " PPP vs otros"',
                    ")",
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Comparativa de dúos reales de Chivas sin sesgo de muestra pequeña ni de Suplente/Ausente (4 líneas).",
        },
        {
            "name": "P2 Bloque Duplas LigaMX",
            "expression": "\n".join(
                [
                    "VAR Nl = UNICHAR(10)",
                    'VAR EraVal = IF(HASONEVALUE(fact_chivas_partidos[era_dt]), SELECTEDVALUE(fact_chivas_partidos[era_dt]), "Global")',
                    "VAR AlcObjetivo =",
                    "    SWITCH(",
                    "        EraVal,",
                    '        "Era Milito", "Era Milito (Ap25-Ap26)",',
                    '        "Pre-Milito", "Pre-Milito (Ap24-Cl25)",',
                    '        "Global (Ap24-Ap26)"',
                    "    )",
                    "VAR NClubes = CALCULATE(COUNTROWS(agg_ligamx_duplas_mediocentros), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo)",
                    "VAR AncVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[indice_ancla_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)",
                    "VAR RkAnc = CALCULATE(MIN(agg_ligamx_duplas_mediocentros[ranking_ancla_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)",
                    "VAR PasVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[pases_precisos_90_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)",
                    "VAR RkPas = CALCULATE(MIN(agg_ligamx_duplas_mediocentros[ranking_pases_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)",
                    "VAR PctVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[pases_cmp_pct_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)",
                    "VAR TklVal = CALCULATE(MAX(agg_ligamx_duplas_mediocentros[tkl_plus_int_90_dupla]), REMOVEFILTERS(agg_ligamx_duplas_mediocentros), agg_ligamx_duplas_mediocentros[alcance] = AlcObjetivo, agg_ligamx_duplas_mediocentros[es_chivas] = 1)",
                    "RETURN",
                    '"• Índice Ancla: " & FORMAT(AncVal, "0.0") & " (#" & FORMAT(RkAnc, "0") & " de " & FORMAT(NClubes, "0") & " LMX)" & Nl &',
                    '"• Pases Prec./90: " & FORMAT(PasVal, "0.0") & " (#" & FORMAT(RkPas, "0") & " Liga MX)" & Nl &',
                    '"• Precisión: " & FORMAT(PctVal, "0.0") & "% · Tkl+Int: " & FORMAT(TklVal, "0.00")',
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Posicionamiento real del doble pivote de Chivas frente a los 19 clubes de Liga MX (3 líneas).",
        },
        {
            "name": "P2 Ficha Completa Colectiva",
            "expression": "\n".join(
                [
                    "[P2 Subtitulo Colectivo]",
                    '& UNICHAR(10) & UNICHAR(10) & "VS. OTROS DÚOS EN CHIVAS" & UNICHAR(10) & [P2 Bloque Duos Chivas]',
                    '& UNICHAR(10) & UNICHAR(10) & "VS. DOBLES PIVOTES LIGA MX" & UNICHAR(10) & [P2 Bloque Duplas LigaMX]',
                    '& UNICHAR(10) & UNICHAR(10) & "BLINDAJE EN ZONA 14" & UNICHAR(10) & [P2 Bloque Blindaje Zona 14]',
                ]
            ),
            "displayFolder": "08. Ficha Colectiva Panel 2",
            "description": "Ficha colectiva integral del Panel 2 en un solo texto multilínea dinámico (sin sesgos).",
        },
    ]


def construir_tabla_medidas(medidas: list[dict[str, Any]]) -> dict[str, Any]:
    """Construye una tabla dedicada exclusivamente a medidas DAX (`_Medidas_DAX`)."""
    return {
        "name": "_Medidas_DAX",
        "description": "Sección dedicada para todas las medidas DAX del proyecto Oso González.",
        "columns": [
            {
                "name": "Id",
                "dataType": "int64",
                "sourceColumn": "Id",
                "isHidden": True,
                "summarizeBy": "none",
            }
        ],
        "partitions": [
            {
                "name": "Partition_Medidas_DAX",
                "mode": "import",
                "source": {
                    "type": "m",
                    "expression": [
                        "let",
                        "    Origen = Table.FromRecords({[Id = 1]}),",
                        '    Tipos = Table.TransformColumnTypes(Origen, {{"Id", Int64.Type}})',
                        "in",
                        "    Tipos",
                    ],
                },
            }
        ],
        "measures": medidas,
    }


def construir_model_bim() -> dict[str, Any]:
    """Ensambla el modelo Tabular completo (14 tablas incl. _Medidas_DAX y radar + 7 relaciones)."""
    medidas = catalogo_medidas_dax()
    tabla_radar = construir_tabla_bim("fact_radar_mediocentros", "fact_radar_mediocentros.csv")
    for col_r in tabla_radar["columns"]:
        if col_r["name"] == "eje_radar":
            col_r["sortByColumn"] = "orden_eje"

    tabla_tiros = construir_tabla_bim("fact_chivas_tiros_espacial", "fact_chivas_tiros_espacial.csv")
    tabla_tiros["columns"].extend(
        [
            {
                "name": "estado_oso_tiro",
                "dataType": "string",
                "type": "calculated",
                "expression": 'IF(fact_chivas_tiros_espacial[oso_en_cancha_flag] = 1, "Con Oso ON", "Sin Oso OFF")',
                "summarizeBy": "none",
            },
            {
                "name": "zona_tiro_etiqueta",
                "dataType": "string",
                "type": "calculated",
                "expression": 'IF(fact_chivas_tiros_espacial[es_zona_14] = 1, "Zona 14 (Frontal)", IF(fact_chivas_tiros_espacial[dentro_area] = 1, "Dentro del Área", "Exterior / Otras"))',
                "summarizeBy": "none",
            },
        ]
    )

    tablas = [
        construir_tabla_medidas(medidas),
        construir_tabla_bim("dim_calendario", "dim_calendario.csv"),
        construir_tabla_bim("dim_competencias", "dim_competencias.csv"),
        construir_tabla_bim("dim_oso_scout_card", "dim_oso_scout_card.csv"),
        construir_tabla_bim("fact_chivas_partidos", "fact_chivas_partidos.csv"),
        construir_tabla_bim("fact_oso_match_logs", "fact_oso_match_logs.csv"),
        construir_tabla_bim("fact_chivas_mediocentros_logs", "fact_chivas_mediocentros_logs.csv"),
        construir_tabla_bim("fact_ligamx_mediocentros", "fact_ligamx_mediocentros.csv"),
        construir_tabla_bim("agg_ligamx_top_mediocentros", "agg_ligamx_top_mediocentros.csv"),
        construir_tabla_bim("agg_ligamx_duplas_mediocentros", "agg_ligamx_duplas_mediocentros.csv"),
        construir_tabla_bim("agg_scouting_similitud_oso", "agg_scouting_similitud_oso.csv"),
        construir_tabla_bim("fact_scouting_jovenes_chivas", "fact_scouting_jovenes_chivas.csv"),
        construir_tabla_bim("fact_mediocentros_heatmap_coords", "fact_mediocentros_heatmap_coords.csv"),
        tabla_tiros,
        tabla_radar,
    ]

    relaciones = [
        {
            "name": "rel_partidos_calendario",
            "fromTable": "fact_chivas_partidos",
            "fromColumn": "fecha",
            "toTable": "dim_calendario",
            "toColumn": "fecha",
        },
        {
            "name": "rel_partidos_competencias",
            "fromTable": "fact_chivas_partidos",
            "fromColumn": "torneo_id",
            "toTable": "dim_competencias",
            "toColumn": "torneo_id",
        },
        {
            "name": "rel_oso_logs_partidos",
            "fromTable": "fact_oso_match_logs",
            "fromColumn": "match_id",
            "toTable": "fact_chivas_partidos",
            "toColumn": "match_id",
        },
        {
            "name": "rel_chivas_mids_partidos",
            "fromTable": "fact_chivas_mediocentros_logs",
            "fromColumn": "match_id",
            "toTable": "fact_chivas_partidos",
            "toColumn": "match_id",
        },
        {
            "name": "rel_tiros_partidos",
            "fromTable": "fact_chivas_tiros_espacial",
            "fromColumn": "match_id",
            "toTable": "fact_chivas_partidos",
            "toColumn": "match_id",
        },
        {
            "name": "rel_heatmaps_partidos",
            "fromTable": "fact_mediocentros_heatmap_coords",
            "fromColumn": "match_id",
            "toTable": "fact_chivas_partidos",
            "toColumn": "match_id",
        },
        {
            "name": "rel_ligamx_competencias",
            "fromTable": "fact_ligamx_mediocentros",
            "fromColumn": "torneo_id",
            "toTable": "dim_competencias",
            "toColumn": "torneo_id",
        },
    ]

    return {
        "name": "ElAnclaDeMilito_OsoGonzalez",
        "compatibilityLevel": 1550,
        "model": {
            "culture": "es-MX",
            "defaultPowerBIDataSourceVersion": "powerBI_V3",
            "tables": tablas,
            "relationships": relaciones,
        },
    }


def escribir_archivos_pbip(model_bim: dict[str, Any]) -> None:
    """Escribe la estructura completa `.pbip`, `.SemanticModel` y `.Report`."""
    PBI_DIR.mkdir(parents=True, exist_ok=True)
    SM_DIR.mkdir(parents=True, exist_ok=True)
    RPT_DIR.mkdir(parents=True, exist_ok=True)

    pbip = {
        "version": "1.0",
        "artifacts": [{"report": {"path": "oso_milito_report.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    (PBI_DIR / "oso_milito_report.pbip").write_text(json.dumps(pbip, indent=2), encoding="utf-8")

    pbism = {"version": "1.0", "settings": {}}
    (SM_DIR / "definition.pbism").write_text(json.dumps(pbism, indent=2), encoding="utf-8")
    (SM_DIR / "model.bim").write_text(json.dumps(model_bim, ensure_ascii=False, indent=2), encoding="utf-8")

    pbir = {
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../oso_milito_report.SemanticModel"}, "byConnection": None},
    }
    (RPT_DIR / "definition.pbir").write_text(json.dumps(pbir, indent=2), encoding="utf-8")

    report_json = {
        "config": json.dumps(
            {
                "version": "5.57",
                "themeCollection": {"baseTheme": {"name": "CY24SU10", "version": "5.57", "type": 2}},
                "settings": {
                    "useStylableVisualContainerHeader": True,
                },
            }
        ),
        "layoutOptimization": 0,
        "sections": [
            {
                "displayName": "01 · Scout Oso González",
                "displayOption": 1,
                "height": 720,
                "width": 1280,
                "name": "ReportSectionScoutOso",
                "ordinal": 0,
                "visualContainers": [],
            },
            {
                "displayName": "02 · Impacto Colectivo & Doble Pivote",
                "displayOption": 1,
                "height": 720,
                "width": 1280,
                "name": "ReportSectionColectivo",
                "ordinal": 1,
                "visualContainers": [],
            },
            {
                "displayName": "03 · Benchmarking Liga MX & Relevos",
                "displayOption": 1,
                "height": 720,
                "width": 1280,
                "name": "ReportSectionLigaMX",
                "ordinal": 2,
                "visualContainers": [],
            },
        ],
    }
    (RPT_DIR / "report.json").write_text(json.dumps(report_json, ensure_ascii=False, indent=2), encoding="utf-8")


def validar_model_bim_con_tom() -> None:
    """Deserializa `model.bim` con el ensamblado oficial `Microsoft.PowerBI.Tabular.dll`."""
    ruta_bim = str((SM_DIR / "model.bim").resolve())
    ps = f"""
$ErrorActionPreference = 'Stop'
Add-Type -Path '{PBI_BIN_DIR}\\Microsoft.PowerBI.Tabular.dll'
$json = [System.IO.File]::ReadAllText('{ruta_bim}', [System.Text.Encoding]::UTF8)
$db = [Microsoft.AnalysisServices.Tabular.JsonSerializer]::DeserializeDatabase($json)
Write-Output ("VALIDACION TOM OK -> Tablas: " + $db.Model.Tables.Count + " | Relaciones: " + $db.Model.Relationships.Count + " | Medidas: " + ($db.Model.Tables | ForEach-Object {{ $_.Measures.Count }} | Measure-Object -Sum).Sum)
"""
    res = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=20)
    if res.returncode != 0:
        raise RuntimeError(f"Error al validar model.bim con TOM: {res.stderr.strip()}")
    print(res.stdout.strip())


def main() -> None:
    import sys

    only_model = "--only-model" in sys.argv
    model_bim = construir_model_bim()
    if only_model:
        SM_DIR.mkdir(parents=True, exist_ok=True)
        (SM_DIR / "model.bim").write_text(json.dumps(model_bim, ensure_ascii=False, indent=2), encoding="utf-8")
    else:
        escribir_archivos_pbip(model_bim)
    validar_model_bim_con_tom()
    print(f"Proyecto PBIP {'(solo model.bim) ' if only_model else ''}actualizado en: {PBI_DIR / 'oso_milito_report.pbip'}")


if __name__ == "__main__":
    main()
