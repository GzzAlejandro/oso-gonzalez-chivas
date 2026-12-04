"""
Extracción modular de estadísticas de jugadores por torneo en Liga MX (Ap24 - Ap26).

Descarga los listados completos por categoría estadística desde FotMob
(`data.fotmob.com/stats/230/...`) para construir el benchmarking de mediocentros
defensivos (DM) y mixtos (CM) por cada torneo.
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

# Forzar IPv4 para evitar latencia en handshakes SSL
urllib3_cn.allowed_gai_family = lambda: socket.AF_INET

BASE_DIR = Path(__file__).resolve().parents[1]
LIGAMX_RAW_DIR = BASE_DIR / "data" / "raw" / "ligamx"

TORNEOS_LIGAMX: list[dict[str, str]] = [
    {"torneo_id": "LMX_AP24", "season": "2024/2025 - Apertura", "era_dt": "Pre-Milito"},
    {"torneo_id": "LMX_CL25", "season": "2024/2025 - Clausura", "era_dt": "Pre-Milito"},
    {"torneo_id": "LMX_AP25", "season": "2025/2026 - Apertura", "era_dt": "Era Milito"},
    {"torneo_id": "LMX_CL26", "season": "2025/2026 - Clausura", "era_dt": "Era Milito"},
    {"torneo_id": "LMX_AP26", "season": "2026/2027 - Apertura", "era_dt": "Era Milito"},
]

# Categorías clave de rendimiento para mediocentros defensivos y mixtos
METRICAS_OBJETIVO: set[str] = {
    "mins_played.json",
    "rating.json",
    "accurate_pass.json",
    "accurate_long_balls.json",
    "lbp_total.json",
    "total_att_assist.json",
    "big_chance_created.json",
    "expected_assists_per_90.json",
    "expected_goals_per_90.json",
    "goals_per_90.json",
    "won_contest.json",
    "defensive_contributions.json",
    "total_tackle.json",
    "interception.json",
    "effective_clearance.json",
    "outfielder_block.json",
    "ball_recovery.json",
    "poss_won_att_3rd.json",
    "fouls.json",
    "yellow_card.json",
    "red_card.json",
}


def crear_sesion_http() -> cloudscraper.CloudScraper:
    """Crea una sesión HTTP con cabeceras de navegador."""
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
    """Descarga un JSON con reintentos ante fallos temporales de red."""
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
    """Guarda un objeto JSON formateado en disco."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def extraer_torneo_ligamx(
    sesion: cloudscraper.CloudScraper, torneo: dict[str, str], forzar: bool
) -> tuple[int, int]:
    """Descarga todas las categorías estadísticas disponibles para un torneo."""
    torneo_id = torneo["torneo_id"]
    carpeta_torneo = LIGAMX_RAW_DIR / torneo_id
    carpeta_torneo.mkdir(parents=True, exist_ok=True)

    season_q = urllib.parse.quote(torneo["season"])
    url_liga = f"https://www.fotmob.com/api/data/leagues?id=230&season={season_q}"
    liga_json = descargar_json_con_reintento(sesion, url_liga)

    categorias = liga_json.get("stats", {}).get("players", [])
    disponibles: list[dict[str, str]] = []
    descargados = 0
    en_cache = 0

    for cat in categorias:
        fetch_url = cat.get("fetchAllUrl")
        if not fetch_url:
            continue
        nombre_archivo = fetch_url.rstrip("/").split("/")[-1]
        if nombre_archivo not in METRICAS_OBJETIVO:
            continue

        disponibles.append(
            {
                "archivo": nombre_archivo,
                "header": cat.get("header", ""),
                "url": fetch_url,
            }
        )
        ruta_destino = carpeta_torneo / nombre_archivo
        if ruta_destino.exists() and ruta_destino.stat().st_size > 100 and not forzar:
            en_cache += 1
            continue

        datos_cat = descargar_json_con_reintento(sesion, fetch_url)
        guardar_json(ruta_destino, datos_cat)
        descargados += 1
        time.sleep(0.12)

    manifest = {
        "torneo_id": torneo_id,
        "season": torneo["season"],
        "era_dt": torneo["era_dt"],
        "categorias_disponibles": disponibles,
    }
    guardar_json(carpeta_torneo / "manifest.json", manifest)
    print(
        f"  - {torneo_id} ({torneo['season']}): {len(disponibles)} métricas "
        f"({descargados} descargadas, {en_cache} en caché)"
    )
    return descargados, en_cache


def ejecutar_extraccion(forzar: bool = False) -> None:
    """Ejecuta la extracción por torneo para los 5 torneos de Liga MX."""
    LIGAMX_RAW_DIR.mkdir(parents=True, exist_ok=True)
    sesion = crear_sesion_http()
    total_desc = 0
    total_cache = 0

    for torneo in TORNEOS_LIGAMX:
        desc, cache = extraer_torneo_ligamx(sesion, torneo, forzar=forzar)
        total_desc += desc
        total_cache += cache

    print(
        f"\nExtracción Liga MX finalizada: {len(TORNEOS_LIGAMX)} torneos procesados "
        f"({total_desc} archivos descargados, {total_cache} desde caché)."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Extractor de métricas Liga MX por torneo.")
    parser.add_argument("--force", action="store_true", help="Re-descargar archivos cacheados.")
    args = parser.parse_args()
    ejecutar_extraccion(forzar=args.force)


if __name__ == "__main__":
    main()
