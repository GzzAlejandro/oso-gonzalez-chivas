"""
Extracción modular de partidos oficiales de Chivas (2024-25 a Apertura 2026).

Fuente primaria: FotMob JSON API (Liga MX, Leagues Cup y Concacaf Champions Cup).
Respaldo complementario: ESPN API para el partido de Play-In Apertura 2024 no
indexado en FotMob y validación cruzada de completitud de calendario.
"""

from __future__ import annotations

import argparse
import json
import socket
import time
import urllib.parse
from pathlib import Path
from typing import Any

import cloudscraper
import urllib3.util.connection as urllib3_cn

# Forzar IPv4 para evitar latencia/timeouts en handshakes SSL hacia FotMob
urllib3_cn.allowed_gai_family = lambda: socket.AF_INET

CHIVAS_FOTMOB_ID = "7807"
CHIVAS_ESPN_ID = "219"
OSO_FOTMOB_ID = "430764"

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
MATCHES_DIR = RAW_DIR / "matches"

# Catálogo ordenado cronológicamente de torneos oficiales en alcance (Opción A)
TORNEOS_OBJETIVO: list[dict[str, Any]] = [
    {
        "torneo_id": "LMX_AP24",
        "league_id": 230,
        "season": "2024/2025 - Apertura",
        "competencia": "Liga MX",
        "torneo_nombre": "Apertura 2024",
        "tipo_torneo": "Liga",
        "temporada": "2024-25",
        "era_default": "Pre-Milito",
        "orden_cronologico": 1,
    },
    {
        "torneo_id": "LC_2024",
        "league_id": 10043,
        "season": "2024",
        "competencia": "Leagues Cup",
        "torneo_nombre": "Leagues Cup 2024",
        "tipo_torneo": "Copa Internacional",
        "temporada": "2024-25",
        "era_default": "Pre-Milito",
        "orden_cronologico": 2,
    },
    {
        "torneo_id": "LMX_CL25",
        "league_id": 230,
        "season": "2024/2025 - Clausura",
        "competencia": "Liga MX",
        "torneo_nombre": "Clausura 2025",
        "tipo_torneo": "Liga",
        "temporada": "2024-25",
        "era_default": "Pre-Milito",
        "orden_cronologico": 3,
    },
    {
        "torneo_id": "CCC_2025",
        "league_id": 297,
        "season": "2025",
        "competencia": "Concacaf Champions Cup",
        "torneo_nombre": "Concacaf Champions Cup 2025",
        "tipo_torneo": "Copa Internacional",
        "temporada": "2024-25",
        "era_default": "Pre-Milito",
        "orden_cronologico": 4,
    },
    {
        "torneo_id": "LMX_AP25",
        "league_id": 230,
        "season": "2025/2026 - Apertura",
        "competencia": "Liga MX",
        "torneo_nombre": "Apertura 2025",
        "tipo_torneo": "Liga",
        "temporada": "2025-26",
        "era_default": "Era Milito",
        "orden_cronologico": 5,
    },
    {
        "torneo_id": "LC_2025",
        "league_id": 10043,
        "season": "2025",
        "competencia": "Leagues Cup",
        "torneo_nombre": "Leagues Cup 2025",
        "tipo_torneo": "Copa Internacional",
        "temporada": "2025-26",
        "era_default": "Era Milito",
        "orden_cronologico": 6,
    },
    {
        "torneo_id": "LMX_CL26",
        "league_id": 230,
        "season": "2025/2026 - Clausura",
        "competencia": "Liga MX",
        "torneo_nombre": "Clausura 2026",
        "tipo_torneo": "Liga",
        "temporada": "2025-26",
        "era_default": "Era Milito",
        "orden_cronologico": 7,
    },
    {
        "torneo_id": "CCC_2026",
        "league_id": 297,
        "season": "2026",
        "competencia": "Concacaf Champions Cup",
        "torneo_nombre": "Concacaf Champions Cup 2026",
        "tipo_torneo": "Copa Internacional",
        "temporada": "2025-26",
        "era_default": "Era Milito",
        "orden_cronologico": 8,
    },
    {
        "torneo_id": "LC_2026",
        "league_id": 10043,
        "season": "2026",
        "competencia": "Leagues Cup",
        "torneo_nombre": "Leagues Cup 2026",
        "tipo_torneo": "Copa Internacional",
        "temporada": "2026-27",
        "era_default": "Era Milito",
        "orden_cronologico": 9,
    },
    {
        "torneo_id": "LMX_AP26",
        "league_id": 230,
        "season": "2026/2027 - Apertura",
        "competencia": "Liga MX",
        "torneo_nombre": "Apertura 2026",
        "tipo_torneo": "Liga",
        "temporada": "2026-27",
        "era_default": "Era Milito",
        "orden_cronologico": 10,
    },
]


def crear_sesion_http() -> cloudscraper.CloudScraper:
    """Crea una sesión HTTP compatible con Cloudflare y cabeceras estándar."""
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


def descargar_json_con_reintento(
    sesion: cloudscraper.CloudScraper, url: str, intentos: int = 3
) -> dict[str, Any]:
    """Descarga un JSON con reintentos exponenciales ante errores transitorios."""
    ultimo_error: Exception | None = None
    for intento in range(1, intentos + 1):
        try:
            resp = sesion.get(url, timeout=15)
            resp.raise_for_status()
            return resp.json()
        except Exception as err:
            ultimo_error = err
            time.sleep(0.6 * intento)
    raise RuntimeError(f"Error al descargar {url}: {ultimo_error}")


def guardar_json(ruta: Path, datos: Any) -> None:
    """Persiste un objeto JSON en disco con codificación UTF-8."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def extraer_partidos_torneo_fotmob(
    sesion: cloudscraper.CloudScraper, torneo: dict[str, Any]
) -> list[dict[str, Any]]:
    """Obtiene los partidos finalizados de Chivas en un torneo desde FotMob."""
    season_q = urllib.parse.quote(torneo["season"])
    url = f"https://www.fotmob.com/api/data/leagues?id={torneo['league_id']}&season={season_q}"
    payload = descargar_json_con_reintento(sesion, url)
    matches = payload.get("fixtures", {}).get("allMatches", [])

    registros: list[dict[str, Any]] = []
    for m in matches:
        home_id = str(m.get("home", {}).get("id", ""))
        away_id = str(m.get("away", {}).get("id", ""))
        if CHIVAS_FOTMOB_ID not in (home_id, away_id):
            continue
        status = m.get("status", {})
        if not status.get("finished"):
            continue
        registros.append(
            {
                "match_id": str(m["id"]),
                "source": "fotmob",
                "torneo_id": torneo["torneo_id"],
                "competencia": torneo["competencia"],
                "torneo_nombre": torneo["torneo_nombre"],
                "tipo_torneo": torneo["tipo_torneo"],
                "temporada": torneo["temporada"],
                "era_default": torneo["era_default"],
                "orden_cronologico": torneo["orden_cronologico"],
                "round_name": str(m.get("roundName", "")),
                "utc_time": status.get("utcTime", ""),
            }
        )
    return registros


def extraer_respaldo_espn_playin(
    sesion: cloudscraper.CloudScraper, indice_fotmob: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """
    Valida contra ESPN si existe algún partido oficial (ej. Play-In Ap24) ausente en FotMob.
    """
    fechas_fotmob = {r["utc_time"][:10] for r in indice_fotmob if r["competencia"] == "Liga MX"}
    url_sched = (
        f"https://site.api.espn.com/apis/site/v2/sports/soccer/mex.1/teams/"
        f"{CHIVAS_ESPN_ID}/schedule?season=2024"
    )
    sched = descargar_json_con_reintento(sesion, url_sched)
    adicionales: list[dict[str, Any]] = []

    for ev in sched.get("events", []):
        fecha_ev = ev.get("date", "")[:10]
        comp = ev.get("competitions", [{}])[0]
        completado = comp.get("status", {}).get("type", {}).get("completed", False)
        if not completado or fecha_ev in fechas_fotmob:
            continue
        # Evitar falsos negativos por diferencia de un día entre UTC y hora local
        tipo_fase = ev.get("seasonType", {}).get("name", "")
        if "9th" not in tipo_fase and "Play-In" not in tipo_fase and "Play" not in tipo_fase:
            continue

        espn_id = str(ev["id"])
        adicionales.append(
            {
                "match_id": f"espn_{espn_id}",
                "espn_event_id": espn_id,
                "source": "espn",
                "torneo_id": "LMX_AP24",
                "competencia": "Liga MX",
                "torneo_nombre": "Apertura 2024",
                "tipo_torneo": "Liga",
                "temporada": "2024-25",
                "era_default": "Pre-Milito",
                "orden_cronologico": 1,
                "round_name": "Play-In",
                "utc_time": ev.get("date", ""),
            }
        )
    return adicionales


def cachear_detalles_partidos(
    sesion: cloudscraper.CloudScraper, indice: list[dict[str, Any]], forzar: bool
) -> tuple[int, int]:
    """Descarga y guarda en caché el detalle JSON de cada partido del índice."""
    descargados = 0
    en_cache = 0

    for item in indice:
        mid = item["match_id"]
        if item["source"] == "espn":
            ruta = MATCHES_DIR / f"{mid}.json"
            url = (
                "https://site.api.espn.com/apis/site/v2/sports/soccer/mex.1/"
                f"summary?event={item['espn_event_id']}"
            )
        else:
            ruta = MATCHES_DIR / f"match_{mid}.json"
            url = f"https://www.fotmob.com/api/data/matchDetails?matchId={mid}"

        if ruta.exists() and ruta.stat().st_size > 100 and not forzar:
            en_cache += 1
            continue

        datos = descargar_json_con_reintento(sesion, url)
        guardar_json(ruta, datos)
        descargados += 1
        time.sleep(0.15)

    return descargados, en_cache


def ejecutar_extraccion(forzar: bool = False) -> None:
    """Orquesta la descarga de perfiles, índice de partidos y detalles JSON."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    MATCHES_DIR.mkdir(parents=True, exist_ok=True)
    sesion = crear_sesion_http()

    # 1. Guardar ficha de perfil de Fernando "Oso" González
    ruta_oso = RAW_DIR / f"oso_player_{OSO_FOTMOB_ID}.json"
    if not ruta_oso.exists() or forzar:
        oso_data = descargar_json_con_reintento(
            sesion, f"https://www.fotmob.com/api/data/playerData?id={OSO_FOTMOB_ID}"
        )
        guardar_json(ruta_oso, oso_data)

    # 2. Construir índice completo de partidos oficiales de Chivas
    indice: list[dict[str, Any]] = []
    for torneo in TORNEOS_OBJETIVO:
        partidos = extraer_partidos_torneo_fotmob(sesion, torneo)
        print(f"  - {torneo['torneo_id']} ({torneo['torneo_nombre']}): {len(partidos)} partidos FotMob")
        indice.extend(partidos)
        time.sleep(0.15)

    extras_espn = extraer_respaldo_espn_playin(sesion, indice)
    for extra in extras_espn:
        print(f"  - {extra['torneo_id']} ({extra['round_name']}): +1 partido respaldo ESPN ({extra['match_id']})")
        indice.append(extra)

    # Deduplicar manteniendo orden cronológico por fecha UTC
    vistos: set[str] = set()
    indice_unico: list[dict[str, Any]] = []
    for reg in sorted(indice, key=lambda x: (x["orden_cronologico"], x["utc_time"])):
        if reg["match_id"] not in vistos:
            vistos.add(reg["match_id"])
            indice_unico.append(reg)

    guardar_json(RAW_DIR / "chivas_matches_index.json", indice_unico)

    # 3. Descargar JSON completo de cada partido
    descargados, en_cache = cachear_detalles_partidos(sesion, indice_unico, forzar=forzar)
    print(
        f"\nExtracción Chivas finalizada: {len(indice_unico)} partidos totales "
        f"({descargados} descargados ahora, {en_cache} desde caché)."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Extractor de partidos oficiales de Chivas.")
    parser.add_argument("--force", action="store_true", help="Re-descargar archivos ya cacheados.")
    args = parser.parse_args()
    ejecutar_extraccion(forzar=args.force)


if __name__ == "__main__":
    main()
