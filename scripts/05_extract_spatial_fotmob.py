"""
Extracción y procesamiento espacial (Etapa 3) desde FotMob:
  1) Descarga y caché de coordenadas reales de toque/movimiento (`heatmapUrl`)
     para todos los mediocentros de Chivas en cancha `105 x 68` m.
  2) Extracción de coordenadas de tiros realizados y concedidos (`shotmap.shots`)
     en los 91 partidos de Liga MX, etiquetando si Fernando "Oso" González
     estaba en cancha en el minuto exacto de cada disparo y si salió de Zona 14.
  3) Persistencia en SQLite (`chivas_oso.db`) + CSVs `UTF-8-SIG` para Power BI.
"""

from __future__ import annotations

import json
import sqlite3
import socket
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

import cloudscraper
import pandas as pd
import urllib3.util.connection as urllib3_cn

# Forzar IPv4 para evitar latencia en handshakes SSL
urllib3_cn.allowed_gai_family = lambda: socket.AF_INET

CHIVAS_FOTMOB_ID = "7807"
OSO_FOTMOB_ID = "430764"

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
MATCHES_DIR = RAW_DIR / "matches"
HEATMAPS_DIR = RAW_DIR / "heatmaps"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "chivas_oso.db"

CHIVAS_MEDIOCENTROS_ROLES: dict[str, tuple[str, str]] = {
    "430764": ('Fernando "Oso" González', "Ancla DM"),
    "610473": ("Omar Govea", "Organizador DM/CM"),
    "921174": ("Luis Romo", "Híbrido CB/DM"),
    "497838": ("Érick Gutiérrez", "Pivote Mixto DM/CM"),
    "861896": ("Fernando Beltrán", "Interior CM"),
    "1170238": ("Brian Gutiérrez", "Interior Ofensivo CM/AM"),
    "1251789": ("Daniel Aguirre", "Polifuncional DM/CB"),
    "1169763": ("Diego Campillo", "Polifuncional CB/DM"),
    "643749": ("Víctor Guzmán", "Interior Ofensivo CM/AM"),
    "927365": ("Efraín Álvarez", "Mediapunta AM/CM"),
    "951049": ("Kevin Castañeda", "Interior CM/AM"),
}


def crear_sesion_http() -> cloudscraper.CloudScraper:
    """Crea sesión HTTP compatible con Cloudflare."""
    sesion = cloudscraper.create_scraper()
    sesion.headers.update(
        {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
        }
    )
    return sesion


def leer_json(ruta: Path) -> Any:
    """Lee un archivo JSON en UTF-8."""
    return json.loads(ruta.read_text(encoding="utf-8"))


def clasificar_zona_espacial(x: float, y: float) -> dict[str, Any]:
    """
    Clasifica una coordenada (x, y) en cancha 105x68m (ataque izquierda -> derecha;
    eje vertical verificado: y < 22.67 = Carril Izquierdo, y > 45.33 = Carril Derecho).
    """
    if x < 35.0:
        tercio = "1. Tercio Defensivo (0-35m)"
    elif x < 70.0:
        tercio = "2. Tercio Medio (35-70m)"
    else:
        tercio = "3. Tercio Ofensivo (70-105m)"

    if y < 22.67:
        carril = "Carril Izquierdo"
        col_y = 1
    elif y <= 45.33:
        carril = "Carril Central"
        col_y = 2
    else:
        carril = "Carril Derecho"
        col_y = 3

    # Cuadrícula táctica de 18 zonas (6 bandas longitudinales x 3 carriles)
    fila_x = min(6, max(1, int(x // 17.5) + 1))
    zona_18 = f"Z{fila_x}_{col_y}"

    es_ancla = 1 if (25.0 <= x <= 65.0 and 18.0 <= y <= 50.0) else 0
    es_z14 = 1 if (70.0 <= x <= 88.5 and 20.0 <= y <= 48.0) else 0

    return {
        "tercio_campo": tercio,
        "carril_campo": carril,
        "zona_tactica_18": zona_18,
        "es_zona_ancla": es_ancla,
        "es_zona_14_ofensiva": es_z14,
    }


def descargar_heatmaps_disponibles(df_partidos: pd.DataFrame) -> tuple[int, int]:
    """Descarga y guarda en caché los heatmaps de todos los partidos con heatmapUrl."""
    HEATMAPS_DIR.mkdir(parents=True, exist_ok=True)
    sesion = crear_sesion_http()
    descargados = 0
    en_cache = 0

    for mid in df_partidos["match_id"]:
        if str(mid).startswith("espn_"):
            continue
        ruta_match = MATCHES_DIR / f"match_{mid}.json"
        if not ruta_match.exists():
            continue
        datos = leer_json(ruta_match)
        heatmap_url = datos.get("content", {}).get("heatmapUrl")
        if not heatmap_url:
            continue

        ruta_hm = HEATMAPS_DIR / f"heatmap_{mid}.json"
        if ruta_hm.exists() and ruta_hm.stat().st_size > 100:
            en_cache += 1
            continue

        resp = sesion.get(f"https://www.fotmob.com{heatmap_url}", timeout=15)
        resp.raise_for_status()
        ruta_hm.write_text(json.dumps(resp.json(), ensure_ascii=False), encoding="utf-8")
        descargados += 1
        time.sleep(0.15)

    return descargados, en_cache


def extraer_coordenadas_mediocentros(df_partidos: pd.DataFrame) -> pd.DataFrame:
    """Extrae todas las coordenadas (x, y) de toques de los mediocentros de Chivas."""
    filas: list[dict[str, Any]] = []
    meta_partidos = df_partidos.set_index("match_id").to_dict("index")

    for mid, meta in meta_partidos.items():
        ruta_hm = HEATMAPS_DIR / f"heatmap_{mid}.json"
        if not ruta_hm.exists():
            continue
        datos_match = leer_json(MATCHES_DIR / f"match_{mid}.json")
        hd = leer_json(ruta_hm)
        players_svg = hd.get("players", {})
        player_stats = datos_match.get("content", {}).get("playerStats", {})

        for pid, (nombre_jug, rol_mc) in CHIVAS_MEDIOCENTROS_ROLES.items():
            ps = player_stats.get(pid)
            if not ps or not ps.get("optaId"):
                continue
            opta_key = f"p{ps['optaId']}"
            svg_fragment = players_svg.get(opta_key, "")
            if not svg_fragment:
                continue

            try:
                nodos = list(ET.fromstring(f"<root>{svg_fragment}</root>"))
            except ET.ParseError:
                continue

            for idx, el in enumerate(nodos, start=1):
                cx = float(el.attrib["cx"])
                cy = float(el.attrib["cy"])
                zonas = clasificar_zona_espacial(cx, cy)
                filas.append(
                    {
                        "coord_id": f"{mid}_{pid}_{idx}",
                        "match_id": mid,
                        "player_id": pid,
                        "opta_id": str(ps["optaId"]),
                        "jugador": nombre_jug,
                        "rol_mediocampo": rol_mc,
                        "fecha": meta["fecha"],
                        "torneo_id": meta["torneo_id"],
                        "era_dt": meta["era_dt"],
                        "oso_estatus_partido": meta["oso_estatus"],
                        "pareja_mediocampo": meta["pareja_mediocampo"],
                        "x": round(cx, 2),
                        "y": round(cy, 2),
                        **zonas,
                    }
                )

    return pd.DataFrame(filas)


def obtener_ventana_oso_en_cancha(
    datos_match: dict[str, Any], oso_estatus: str, oso_minutos: int
) -> tuple[int, int]:
    """Determina el rango exacto [min_inicio, min_fin] del Oso en cancha."""
    if oso_estatus == "Ausente" or oso_minutos <= 0:
        return -1, -1

    lu = datos_match.get("content", {}).get("lineup", {})
    chv_lu = lu["homeTeam"] if str(lu["homeTeam"]["id"]) == CHIVAS_FOTMOB_ID else lu["awayTeam"]
    nodos = chv_lu.get("starters", []) + chv_lu.get("subs", [])
    oso_node = next((p for p in nodos if str(p.get("id")) == OSO_FOTMOB_ID), None)
    perf = oso_node.get("performance", {}) if oso_node else {}
    sub_evs = perf.get("substitutionEvents", [])
    evs = perf.get("events", [])

    if oso_estatus == "Titular":
        sub_out = next((e.get("time") for e in sub_evs if e.get("type") == "subOut"), None)
        roja = next((e.get("time") for e in evs if e.get("type") in ("redCard", "secondYellow")), None)
        fin = roja or sub_out
        if fin is None:
            fin = 999 if oso_minutos >= 88 else oso_minutos
        return 0, int(fin)

    # Suplente
    sub_in = next((e.get("time") for e in sub_evs if e.get("type") == "subIn"), None)
    sub_out = next((e.get("time") for e in sub_evs if e.get("type") == "subOut"), None)
    inicio = int(sub_in) if sub_in is not None else max(1, 90 - int(oso_minutos))
    fin = int(sub_out) if sub_out is not None else 999
    return inicio, fin


def extraer_tiros_espaciales(df_partidos: pd.DataFrame) -> pd.DataFrame:
    """Extrae coordenadas de todos los tiros realizados y concedidos en Liga MX."""
    filas: list[dict[str, Any]] = []
    meta_partidos = df_partidos.set_index("match_id").to_dict("index")

    for mid, meta in meta_partidos.items():
        if str(mid).startswith("espn_"):
            continue
        datos_match = leer_json(MATCHES_DIR / f"match_{mid}.json")
        shots = datos_match.get("content", {}).get("shotmap", {}).get("shots", [])
        if not shots:
            continue

        teams = datos_match.get("header", {}).get("teams", [])
        mapa_equipos = {str(t["id"]): t["name"] for t in teams}
        min_ini, min_fin = obtener_ventana_oso_en_cancha(
            datos_match, meta["oso_estatus"], int(meta["oso_minutos"])
        )

        for sh in shots:
            x = float(sh.get("x") or 0.0)
            y = float(sh.get("y") or 0.0)
            minuto = int(sh.get("min") or 0)
            team_id = str(sh.get("teamId", ""))
            es_chivas = team_id == CHIVAS_FOTMOB_ID
            tipo_tiro = "Realizado (Chivas)" if es_chivas else "Concedido (Rival)"
            oso_en_cancha = 1 if (min_ini <= minuto <= min_fin and min_ini != -1) else 0
            es_z14 = 1 if (70.0 <= x <= 88.5 and 20.0 <= y <= 48.0) else 0

            filas.append(
                {
                    "shot_id": str(sh.get("id")),
                    "match_id": mid,
                    "fecha": meta["fecha"],
                    "torneo_id": meta["torneo_id"],
                    "era_dt": meta["era_dt"],
                    "tipo_tiro": tipo_tiro,
                    "player_id": str(sh.get("playerId", "")),
                    "jugador": sh.get("playerName", ""),
                    "equipo_tiro": mapa_equipos.get(team_id, ""),
                    "minuto": minuto,
                    "situacion": sh.get("situation", ""),
                    "resultado_tiro": sh.get("eventType", ""),
                    "x": round(x, 2),
                    "y": round(y, 2),
                    "blocked_x": round(float(sh["blockedX"]), 2) if sh.get("blockedX") is not None else None,
                    "blocked_y": round(float(sh["blockedY"]), 2) if sh.get("blockedY") is not None else None,
                    "xg": round(float(sh.get("expectedGoals") or 0.0), 4),
                    "xgot": round(float(sh.get("expectedGoalsOnTarget") or 0.0), 4),
                    "es_bloqueado": 1 if sh.get("isBlocked") else 0,
                    "es_a_puerta": 1 if sh.get("isOnTarget") else 0,
                    "es_gol": 1 if sh.get("eventType") == "Goal" else 0,
                    "dentro_area": 1 if sh.get("isFromInsideBox") else 0,
                    "es_zona_14": es_z14,
                    "oso_en_cancha_flag": oso_en_cancha,
                    "oso_estatus_partido": meta["oso_estatus"],
                    "pareja_mediocampo": meta["pareja_mediocampo"],
                }
            )

    return pd.DataFrame(filas)


def persistir_espacial(df_coords: pd.DataFrame, df_tiros: pd.DataFrame) -> None:
    """Guarda las tablas espaciales en SQLite (con vistas) y CSV UTF-8-SIG."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    df_coords.to_csv(PROCESSED_DIR / "fact_mediocentros_heatmap_coords.csv", index=False, encoding="utf-8-sig")
    df_tiros.to_csv(PROCESSED_DIR / "fact_chivas_tiros_espacial.csv", index=False, encoding="utf-8-sig")

    with sqlite3.connect(DB_PATH) as conn:
        df_coords.to_sql("fact_mediocentros_heatmap_coords", conn, index=False, if_exists="replace")
        df_tiros.to_sql("fact_chivas_tiros_espacial", conn, index=False, if_exists="replace")

        conn.executescript(
            """
            DROP VIEW IF EXISTS vw_mediocentros_huella_espacial;
            DROP VIEW IF EXISTS vw_tiros_concedidos_on_off_zona14;

            CREATE INDEX IF NOT EXISTS idx_coords_jug ON fact_mediocentros_heatmap_coords(jugador, torneo_id);
            CREATE INDEX IF NOT EXISTS idx_tiros_match ON fact_chivas_tiros_espacial(match_id, tipo_tiro, oso_en_cancha_flag);

            CREATE VIEW vw_mediocentros_huella_espacial AS
            SELECT
                jugador,
                rol_mediocampo,
                COUNT(DISTINCT match_id) AS partidos_con_heatmap,
                COUNT(*) AS toques_totales,
                ROUND(AVG(x), 2) AS x_promedio_m,
                ROUND(AVG(y), 2) AS y_promedio_m,
                ROUND(100.0 * AVG(CASE WHEN tercio_campo LIKE '1.%' THEN 1 ELSE 0 END), 1) AS pct_tercio_def,
                ROUND(100.0 * AVG(CASE WHEN tercio_campo LIKE '2.%' THEN 1 ELSE 0 END), 1) AS pct_tercio_med,
                ROUND(100.0 * AVG(CASE WHEN tercio_campo LIKE '3.%' THEN 1 ELSE 0 END), 1) AS pct_tercio_of,
                ROUND(100.0 * AVG(CASE WHEN carril_campo = 'Carril Central' THEN 1 ELSE 0 END), 1) AS pct_carril_central,
                ROUND(100.0 * AVG(es_zona_ancla), 1) AS pct_zona_ancla,
                ROUND(100.0 * AVG(es_zona_14_ofensiva), 1) AS pct_zona_14_ofensiva
            FROM fact_mediocentros_heatmap_coords
            GROUP BY jugador, rol_mediocampo
            ORDER BY toques_totales DESC;

            CREATE VIEW vw_tiros_concedidos_on_off_zona14 AS
            SELECT
                era_dt,
                oso_en_cancha_flag,
                COUNT(*) AS tiros_concedidos,
                ROUND(SUM(xg), 2) AS xga_total,
                ROUND(AVG(xg), 3) AS xg_por_tiro,
                SUM(es_zona_14) AS tiros_zona_14,
                ROUND(SUM(CASE WHEN es_zona_14 = 1 THEN xg ELSE 0 END), 2) AS xga_zona_14,
                SUM(dentro_area) AS tiros_dentro_area,
                ROUND(100.0 * AVG(es_bloqueado), 1) AS pct_bloqueados
            FROM fact_chivas_tiros_espacial
            WHERE tipo_tiro = 'Concedido (Rival)'
            GROUP BY era_dt, oso_en_cancha_flag;
            """
        )


def main() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        df_partidos = pd.read_sql_query("SELECT * FROM fact_chivas_partidos", conn)

    desc, cache = descargar_heatmaps_disponibles(df_partidos)
    print(f"Heatmaps FotMob: {desc} descargados ahora, {cache} en caché.")

    df_coords = extraer_coordenadas_mediocentros(df_partidos)
    df_tiros = extraer_tiros_espaciales(df_partidos)

    assert df_coords["coord_id"].is_unique, "Duplicados en fact_mediocentros_heatmap_coords"
    assert df_tiros["shot_id"].is_unique, "Duplicados en fact_chivas_tiros_espacial"

    persistir_espacial(df_coords, df_tiros)
    print(f"Coordenadas espaciales mediocentros: {len(df_coords)} toques en {df_coords['match_id'].nunique()} partidos.")
    print(f"Tiros espaciales Liga MX: {len(df_tiros)} tiros en {df_tiros['match_id'].nunique()} partidos.")


if __name__ == "__main__":
    main()
