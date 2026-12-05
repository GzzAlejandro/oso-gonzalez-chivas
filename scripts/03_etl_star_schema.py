"""
Pipeline ETL modular: Limpieza, validación de calidad, cálculo del Índice de Ancla
(50% Trabajo Físico / 50% Equilibrio y Pase), persistencia en SQLite (con vistas
analíticas mediante CTEs y Window Functions) y exportación del Star Schema para Power BI.
"""

from __future__ import annotations

import json
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

CHIVAS_FOTMOB_ID = "7807"
CHIVAS_ESPN_ID = "219"
OSO_FOTMOB_ID = "430764"
ZONA_MX = ZoneInfo("America/Mexico_City")

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
MATCHES_DIR = RAW_DIR / "matches"
LIGAMX_RAW_DIR = RAW_DIR / "ligamx"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "chivas_oso.db"

# Códigos posicionales FotMob para mediocentros defensivos (DM) y mixtos (CM)
DM_CODES = {64, 65, 66}
CM_CODES = {73, 74, 75, 76, 77}
HIBRIDOS_CODES = {33, 35, 36, 84, 85, 86}
INTERIORES_CODES = {84, 85, 86}

# Plantilla de mediocentros / pivotes / interiores de Chivas para comparativa intra-plantel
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

ALIAS_JUGADORES: dict[str, str] = {
    "Rubén González": 'Fernando "Oso" González',
    "Fernando Gonzalez": 'Fernando "Oso" González',
    "Fernando González": 'Fernando "Oso" González',
    "Érick Gutiérrez": "Érick Gutiérrez",
    "Erick Gutierrez": "Érick Gutiérrez",
    "Fernando Beltran": "Fernando Beltrán",
    "Fernando Beltrán": "Fernando Beltrán",
    "Luis Romo": "Luis Romo",
    "Omar Govea": "Omar Govea",
    "Victor Guzman": "Víctor Guzmán",
    "Víctor Guzmán": "Víctor Guzmán",
    "Daniel Aguirre": "Daniel Aguirre",
    "Diego Campillo": "Diego Campillo",
    "Efrain Alvarez": "Efraín Álvarez",
    "Efraín Álvarez": "Efraín Álvarez",
    "Brian Gutierrez": "Brian Gutiérrez",
    "Brian Gutiérrez": "Brian Gutiérrez",
    "Kevin Castaneda": "Kevin Castañeda",
    "Kevin Castañeda": "Kevin Castañeda",
}

PRIORIDAD_SOCIOS = [
    "Omar Govea",
    "Luis Romo",
    "Érick Gutiérrez",
    "Fernando Beltrán",
    "Brian Gutiérrez",
    "Daniel Aguirre",
    "Diego Campillo",
    "Víctor Guzmán",
    "Efraín Álvarez",
    "Kevin Castañeda",
]

MESES_ES = {
    1: "Enero",
    2: "Febrero",
    3: "Marzo",
    4: "Abril",
    5: "Mayo",
    6: "Junio",
    7: "Julio",
    8: "Agosto",
    9: "Septiembre",
    10: "Octubre",
    11: "Noviembre",
    12: "Diciembre",
}

DIAS_ES = {
    0: "Lunes",
    1: "Martes",
    2: "Miércoles",
    3: "Jueves",
    4: "Viernes",
    5: "Sábado",
    6: "Domingo",
}


def leer_json(ruta: Path) -> Any:
    """Lee un archivo JSON desde disco en codificación UTF-8."""
    return json.loads(ruta.read_text(encoding="utf-8"))


def normalizar_nombre(nombre: str | None) -> str:
    """Estandariza tildes y variantes de nombres de jugadores."""
    if not nombre:
        return ""
    limpio = nombre.strip()
    return ALIAS_JUGADORES.get(limpio, limpio)


def convertir_fecha_mx(utc_iso: str) -> str:
    """Convierte marca temporal UTC a fecha local en Ciudad de México (YYYY-MM-DD)."""
    dt_utc = datetime.fromisoformat(utc_iso.replace("Z", "+00:00")).astimezone(timezone.utc)
    return dt_utc.astimezone(ZONA_MX).strftime("%Y-%m-%d")


def resolver_dt_y_era(fecha_mx: str) -> tuple[str, str]:
    """
    Asigna el director técnico oficial y la era analítica según fecha del partido.
    Corrige omisiones y retrasos de metadatos en FotMob (ej. Gerardo Espinoza).
    """
    if fecha_mx <= "2024-10-06":
        return "Fernando Gago", "Pre-Milito"
    if fecha_mx <= "2024-11-25":
        return "Arturo Ortega", "Pre-Milito"
    if fecha_mx <= "2025-03-03":
        return "Óscar García", "Pre-Milito"
    if fecha_mx <= "2025-05-01":
        return "Gerardo Espinoza", "Pre-Milito"
    return "Gabriel Milito", "Era Milito"


def clasificar_fase_y_jornada(torneo_id: str, round_name: str, match_round: str = "") -> tuple[str, str]:
    """Normaliza la fase competitiva y etiqueta de jornada."""
    rn = (round_name or match_round or "").strip()
    if torneo_id.startswith("LC_"):
        if rn.isdigit():
            return "Fase de Grupos", f"J{rn}"
        return "Eliminatoria", rn or "Fase Final"
    if torneo_id.startswith("CCC_"):
        return "Eliminatoria", rn or "Ronda 1"
    if rn.isdigit():
        return "Regular", f"J{rn}"
    if "play" in rn.lower():
        return "Play-In", "Play-In"
    return "Liguilla", rn or "Liguilla"


def extraer_numero(valor: Any) -> float | None:
    """Convierte valores numéricos o cadenas (ej. '1.30') a float de forma segura."""
    if valor is None or valor == "":
        return None
    if isinstance(valor, (int, float)):
        return float(valor)
    coincidencia = re.search(r"-?\d+(?:\.\d+)?", str(valor))
    return float(coincidencia.group(0)) if coincidencia else None


def extraer_porcentaje_texto(valor: Any) -> float | None:
    """Extrae el porcentaje entre paréntesis de cadenas como '499 (84%)'."""
    if valor is None:
        return None
    coincidencia = re.search(r"\((\d+(?:\.\d+)?)%\)", str(valor))
    if coincidencia:
        return float(coincidencia.group(1))
    return extraer_numero(valor)


def extraer_stats_equipo_fotmob(
    contenido: dict[str, Any], idx_chivas: int
) -> dict[str, float | None]:
    """Extrae métricas colectivas de Chivas y del rival desde content.stats."""
    idx_rival = 1 - idx_chivas
    bloques = contenido.get("stats", {}).get("Periods", {}).get("All", {}).get("stats", [])
    por_clave: dict[str, list[Any]] = {}

    for grupo in bloques:
        for item in grupo.get("stats", []):
            clave = item.get("key")
            vals = item.get("stats")
            if clave and isinstance(vals, list) and len(vals) == 2 and vals[0] is not None:
                por_clave.setdefault(clave, vals)

    def val(clave: str, idx: int) -> float | None:
        arr = por_clave.get(clave)
        return extraer_numero(arr[idx]) if arr else None

    xg_f = val("expected_goals", idx_chivas)
    xga_c = val("expected_goals", idx_rival)
    xg_diff = round(xg_f - xga_c, 2) if (xg_f is not None and xga_c is not None) else None

    pases_arr = por_clave.get("accurate_passes")
    pases_pct = extraer_porcentaje_texto(pases_arr[idx_chivas]) if pases_arr else None

    return {
        "xg_favor": xg_f,
        "xga_contra": xga_c,
        "xg_diff": xg_diff,
        "big_chances_favor": val("big_chance", idx_chivas),
        "big_chances_contra": val("big_chance", idx_rival),
        "tiros_favor": val("total_shots", idx_chivas),
        "tiros_contra": val("total_shots", idx_rival),
        "tiros_contra_area": val("shots_inside_box", idx_rival),
        "posesion_pct": val("BallPossesion", idx_chivas),
        "pases_cmp_pct_equipo": pases_pct,
    }


CORE_PIVOTES_IDS = {"610473", "497838", "861896"}  # Omar Govea, Érick Gutiérrez, Fernando Beltrán
NO_MEDIOCENTROS_IDS = {"215428", "1432212", "70409", "693676", "1456983"}  # Delanteros/laterales puros


def detectar_sociedad_mediocampo(
    starters: list[dict[str, Any]], formacion: str, oso_titular: bool
) -> tuple[str, str]:
    """
    Identifica al compañero principal del 'Oso' en la base del mediocampo
    a partir de la formación, códigos posicionales y catálogo de mediocentros,
    protegiendo ante inversiones posicionales puntuales de FotMob.
    """
    if not oso_titular:
        return "Sin Oso Titular", "Sin Oso Titular"

    codigos_base = DM_CODES | CM_CODES
    codigos_romo_mc = codigos_base | {72, 78, 84, 85, 86}
    candidatos: list[str] = []

    for jug in starters:
        pid = str(jug.get("id"))
        if pid == OSO_FOTMOB_ID or pid in NO_MEDIOCENTROS_IDS:
            continue
        pos_id = jug.get("positionId")

        if pid in CORE_PIVOTES_IDS:
            es_mc_real = True
        elif pid == "921174":
            # Incluir a Luis Romo solo cuando actúa en mediocampo (no como líbero/central)
            es_mc_real = pos_id in codigos_romo_mc
        else:
            es_base = pos_id in codigos_base
            es_interior_mc = (
                formacion in ("4-1-4-1", "4-1-3-2")
                and pos_id in INTERIORES_CODES
                and pid in CHIVAS_MEDIOCENTROS_ROLES
            )
            es_mc_real = es_base or es_interior_mc

        if es_mc_real:
            candidatos.append(normalizar_nombre(jug.get("name", "")))

    if not candidatos:
        return "Sin Compañero MC", "Oso (Pivote Único)"

    elegido = candidatos[0]
    for socio in PRIORIDAD_SOCIOS:
        if socio in candidatos:
            elegido = socio
            break

    etiquetas_conocidas = {
        "Omar Govea": "Oso + Omar Govea",
        "Luis Romo": "Oso + Luis Romo",
        "Érick Gutiérrez": "Oso + Érick Gutiérrez",
        "Fernando Beltrán": "Oso + Fernando Beltrán",
    }
    pareja = etiquetas_conocidas.get(elegido, "Oso + Otro MC")
    return elegido, pareja


def extraer_metricas_jugador_fotmob(
    match_id: str,
    player_id: str,
    jugador_nombre: str,
    rol_mediocampo: str,
    fecha_mx: str,
    torneo_id: str,
    era_dt: str,
    titular_flag: int,
    pos_id: int | None,
    player_stats: dict[str, Any],
    eventos_perf: list[dict[str, Any]],
) -> dict[str, Any] | None:
    """Construye el registro individual de rendimiento de un mediocampista en un partido."""
    stats_cats = player_stats.get("stats", [])
    if not stats_cats:
        return None

    mapa_stats: dict[str, dict[str, Any]] = {}
    for cat in stats_cats:
        for k, v in cat.get("stats", {}).items():
            if isinstance(v, dict) and "stat" in v:
                mapa_stats[k] = v["stat"]

    def get_val(nombre: str, campo: str = "value", default: float | None = 0.0) -> float | None:
        st = mapa_stats.get(nombre)
        if not st:
            return default
        v = st.get(campo)
        return float(v) if v is not None else default

    minutos = int(get_val("Minutes played", "value", 0) or 0)
    if minutos <= 0:
        return None

    pases_cmp = int(get_val("Accurate passes", "value", 0) or 0)
    pases_att = int(get_val("Accurate passes", "total", 0) or 0)
    pases_pct = round(100.0 * pases_cmp / pases_att, 1) if pases_att > 0 else None

    largos_cmp = int(get_val("Accurate long balls", "value", 0) or 0)
    largos_att = int(get_val("Accurate long balls", "total", 0) or 0)
    largos_pct = round(100.0 * largos_cmp / largos_att, 1) if largos_att > 0 else None

    terr_g = int(get_val("Ground duels won", "value", 0) or 0)
    terr_t = int(get_val("Ground duels won", "total", 0) or 0)
    terr_pct = round(100.0 * terr_g / terr_t, 1) if terr_t > 0 else None

    aer_g = int(get_val("Aerial duels won", "value", 0) or 0)
    aer_t = int(get_val("Aerial duels won", "total", 0) or 0)
    aer_pct = round(100.0 * aer_g / aer_t, 1) if aer_t > 0 else None

    tkl = int(get_val("Tackles", "value", 0) or 0)
    inter = int(get_val("Interceptions", "value", 0) or 0)

    amarillas = sum(1 for ev in eventos_perf if ev.get("type") in ("yellowCard", "secondYellow"))
    rojas = sum(1 for ev in eventos_perf if ev.get("type") in ("redCard", "secondYellow"))

    if pos_id in DM_CODES:
        pos_tactica = "DM"
    elif pos_id in CM_CODES:
        pos_tactica = "CM"
    elif pos_id in {33, 35, 37}:
        pos_tactica = "CB"
    elif pos_id in INTERIORES_CODES:
        pos_tactica = "AM/CM"
    else:
        pos_tactica = "DM/CM"

    return {
        "match_id": match_id,
        "player_id": player_id,
        "jugador": jugador_nombre,
        "rol_mediocampo": rol_mediocampo,
        "fecha": fecha_mx,
        "torneo_id": torneo_id,
        "era_dt": era_dt,
        "minutos": minutos,
        "titular": titular_flag,
        "posicion_id": pos_id,
        "posicion_tactica": pos_tactica,
        "rating": get_val("FotMob rating", "value", None),
        "toques": int(get_val("Touches", "value", 0) or 0),
        "pases_cmp": pases_cmp,
        "pases_att": pases_att,
        "pases_cmp_pct": pases_pct,
        "pases_ultimo_tercio": int(get_val("Passes into final third", "value", 0) or 0),
        "ocasiones_creadas": int(get_val("Chances created", "value", 0) or 0),
        "balones_largos_cmp": largos_cmp,
        "balones_largos_att": largos_att,
        "balones_largos_pct": largos_pct,
        "tkl_total": tkl,
        "intercepciones": inter,
        "tkl_plus_int": tkl + inter,
        "acciones_defensivas": int(get_val("Defensive actions", "value", 0) or 0),
        "recuperaciones": int(get_val("Recoveries", "value", 0) or 0),
        "bloqueos": int(get_val("Blocks", "value", 0) or 0),
        "despejes": int(get_val("Clearances", "value", 0) or 0),
        "duelos_terrestres_ganados": terr_g,
        "duelos_terrestres_totales": terr_t,
        "duelos_terrestres_pct": terr_pct,
        "duelos_aereos_ganados": aer_g,
        "duelos_aereos_totales": aer_t,
        "duelos_aereos_pct": aer_pct,
        "faltas_cometidas": int(get_val("Fouls committed", "value", 0) or 0),
        "faltas_recibidas": int(get_val("Was fouled", "value", 0) or 0),
        "amarillas": amarillas,
        "rojas": rojas,
    }


def procesar_partido_espn(item: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any] | None]:
    """Procesa el partido de respaldo en ESPN (Play-In Apertura 2024 vs Atlas)."""
    mid = item["match_id"]
    datos = leer_json(MATCHES_DIR / f"{mid}.json")
    fecha_mx = convertir_fecha_mx(item["utc_time"])
    dt_nombre, era_dt = resolver_dt_y_era(fecha_mx)

    comp = datos["header"]["competitions"][0]
    competidores = comp["competitors"]
    chivas_c = next(c for c in competidores if str(c["id"]) == CHIVAS_ESPN_ID)
    rival_c = next(c for c in competidores if str(c["id"]) != CHIVAS_ESPN_ID)

    condicion = "Local" if chivas_c.get("homeAway") == "home" else "Visitante"
    gf = int(chivas_c["score"])
    gc = int(rival_c["score"])
    resultado = "V" if gf > gc else ("D" if gf < gc else "E")
    puntos = 3 if resultado == "V" else (1 if resultado == "E" else 0)

    stats_espn: dict[str, dict[str, float | None]] = {}
    for t_blk in datos.get("boxscore", {}).get("teams", []):
        tid = str(t_blk.get("team", {}).get("id", ""))
        stats_espn[tid] = {
            st["name"]: extraer_numero(st.get("displayValue"))
            for st in t_blk.get("statistics", [])
            if "name" in st
        }
    st_chv = stats_espn.get(CHIVAS_ESPN_ID, {})
    st_riv = stats_espn.get(str(rival_c["id"]), {})

    chv_roster = next(
        r for r in datos.get("rosters", []) if str(r.get("team", {}).get("id")) == CHIVAS_ESPN_ID
    )
    formacion = chv_roster.get("formation", "4-2-3-1")
    oso_entry = next(
        (
            pl
            for pl in chv_roster.get("roster", [])
            if "gonz" in pl.get("athlete", {}).get("displayName", "").lower()
            and "fernando" in pl.get("athlete", {}).get("displayName", "").lower()
        ),
        None,
    )
    oso_titular = 1 if (oso_entry and oso_entry.get("starter")) else 0
    oso_min = 90 if (oso_titular and not oso_entry.get("subbedOut")) else 0
    oso_estatus = "Titular" if oso_titular else "Ausente"

    partido = {
        "match_id": mid,
        "fecha": fecha_mx,
        "torneo_id": item["torneo_id"],
        "fase": "Play-In",
        "jornada": "Play-In",
        "dt_nombre": dt_nombre,
        "era_dt": era_dt,
        "condicion": condicion,
        "rival": rival_c["team"]["displayName"],
        "formacion_chivas": formacion,
        "goles_favor": gf,
        "goles_contra": gc,
        "xg_favor": None,
        "xga_contra": None,
        "xg_diff": None,
        "big_chances_favor": None,
        "big_chances_contra": None,
        "tiros_favor": st_chv.get("totalShots"),
        "tiros_contra": st_riv.get("totalShots"),
        "tiros_contra_area": None,
        "posesion_pct": st_chv.get("possessionPct"),
        "pases_cmp_pct_equipo": None,
        "resultado": resultado,
        "puntos": puntos,
        "porteria_cero": 1 if gc == 0 else 0,
        "definido_penales": 0,
        "ganador_penales": None,
        "oso_estatus": oso_estatus,
        "oso_on_pitch_flag": 1 if oso_min >= 45 else 0,
        "oso_minutos": oso_min,
        "companero_pivote": "Érick Gutiérrez",
        "pareja_mediocampo": "Oso + Érick Gutiérrez",
    }

    oso_stats_map = {
        st["name"]: extraer_numero(st.get("displayValue"))
        for st in (oso_entry.get("stats", []) if oso_entry else [])
    }
    oso_log = (
        {
            "match_id": mid,
            "player_id": OSO_FOTMOB_ID,
            "jugador": 'Fernando "Oso" González',
            "rol_mediocampo": "Ancla DM",
            "fecha": fecha_mx,
            "torneo_id": item["torneo_id"],
            "era_dt": era_dt,
            "minutos": oso_min,
            "titular": oso_titular,
            "posicion_id": 64,
            "posicion_tactica": "DM",
            "rating": None,
            "toques": None,
            "pases_cmp": None,
            "pases_att": None,
            "pases_cmp_pct": None,
            "pases_ultimo_tercio": None,
            "ocasiones_creadas": None,
            "balones_largos_cmp": None,
            "balones_largos_att": None,
            "balones_largos_pct": None,
            "tkl_total": None,
            "intercepciones": None,
            "tkl_plus_int": None,
            "acciones_defensivas": None,
            "recuperaciones": None,
            "bloqueos": None,
            "despejes": None,
            "duelos_terrestres_ganados": None,
            "duelos_terrestres_totales": None,
            "duelos_terrestres_pct": None,
            "duelos_aereos_ganados": None,
            "duelos_aereos_totales": None,
            "duelos_aereos_pct": None,
            "faltas_cometidas": int(oso_stats_map.get("foulsCommitted", 0) or 0),
            "faltas_recibidas": int(oso_stats_map.get("foulsSuffered", 0) or 0),
            "amarillas": int(oso_stats_map.get("yellowCards", 0) or 0),
            "rojas": int(oso_stats_map.get("redCards", 0) or 0),
        }
        if oso_min > 0
        else None
    )
    return partido, oso_log


def construir_tablas_partidos_y_chivas_logs() -> (
    tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]
):
    """
    Procesa los 92 partidos oficiales de Liga MX (2024-25 a Apertura 2026) y retorna:
    (dim_competencias, fact_chivas_partidos, fact_oso_match_logs, fact_chivas_mediocentros_logs)
    """
    indice = leer_json(RAW_DIR / "chivas_matches_index.json")

    comps_unicas: dict[str, dict[str, Any]] = {}
    filas_partidos: list[dict[str, Any]] = []
    filas_oso: list[dict[str, Any]] = []
    filas_chivas_mids: list[dict[str, Any]] = []

    for item in indice:
        tid = str(item.get("torneo_id", ""))
        if not tid.startswith("LMX_"):
            continue
        if tid not in comps_unicas:
            comps_unicas[tid] = {
                "torneo_id": tid,
                "competencia": item["competencia"],
                "torneo_nombre": item["torneo_nombre"],
                "tipo_torneo": item["tipo_torneo"],
                "temporada": item["temporada"],
                "era_default": item["era_default"],
                "orden_cronologico": item["orden_cronologico"],
            }

        if item["source"] == "espn":
            partido, oso_log = procesar_partido_espn(item)
            filas_partidos.append(partido)
            if oso_log:
                filas_oso.append(oso_log)
            continue

        mid = item["match_id"]
        datos = leer_json(MATCHES_DIR / f"match_{mid}.json")
        gen = datos.get("general", {})
        hdr = datos.get("header", {})
        cnt = datos.get("content", {})

        fecha_mx = convertir_fecha_mx(gen.get("matchTimeUTCDate") or item["utc_time"])
        dt_nombre, era_dt = resolver_dt_y_era(fecha_mx)
        fase, jornada = clasificar_fase_y_jornada(tid, item["round_name"], gen.get("matchRound", ""))

        teams = hdr.get("teams", [])
        idx_chv = 0 if str(teams[0].get("id")) == CHIVAS_FOTMOB_ID else 1
        idx_riv = 1 - idx_chv
        condicion = "Local" if idx_chv == 0 else "Visitante"
        rival = teams[idx_riv].get("name", "")
        gf = int(teams[idx_chv].get("score", 0))
        gc = int(teams[idx_riv].get("score", 0))
        resultado = "V" if gf > gc else ("D" if gf < gc else "E")
        puntos = 3 if resultado == "V" else (1 if resultado == "E" else 0)

        pen_loser = hdr.get("status", {}).get("whoLostOnPenalties")
        definido_penales = 1 if pen_loser else 0
        ganador_penales = None
        if pen_loser:
            ganador_penales = (
                teams[1]["name"] if pen_loser == teams[0]["name"] else teams[0]["name"]
            )

        stats_eq = extraer_stats_equipo_fotmob(cnt, idx_chv)

        lu = cnt.get("lineup", {})
        chv_lu = lu["homeTeam"] if str(lu["homeTeam"]["id"]) == CHIVAS_FOTMOB_ID else lu["awayTeam"]
        formacion = chv_lu.get("formation", "")
        starters = chv_lu.get("starters", [])
        subs = chv_lu.get("subs", [])
        player_stats_all = cnt.get("playerStats", {})

        # Mapear nodos en alineación para extraer a todos los mediocentros de Chivas
        nodos_chivas: dict[str, tuple[int, dict[str, Any]]] = {}
        for pl in starters:
            nodos_chivas[str(pl.get("id"))] = (1, pl)
        for pl in subs:
            pid = str(pl.get("id"))
            if pid not in nodos_chivas:
                nodos_chivas[pid] = (0, pl)

        oso_minutos = 0
        oso_titular_flag = 0
        for pid, (nombre_norm, rol_mc) in CHIVAS_MEDIOCENTROS_ROLES.items():
            if pid not in nodos_chivas and pid not in player_stats_all:
                continue
            titular_fl, nodo = nodos_chivas.get(pid, (0, {}))
            ps = player_stats_all.get(pid, {})
            eventos = nodo.get("performance", {}).get("events", []) if nodo else []
            reg = extraer_metricas_jugador_fotmob(
                match_id=mid,
                player_id=pid,
                jugador_nombre=nombre_norm,
                rol_mediocampo=rol_mc,
                fecha_mx=fecha_mx,
                torneo_id=tid,
                era_dt=era_dt,
                titular_flag=titular_fl,
                pos_id=nodo.get("positionId") if nodo else None,
                player_stats=ps,
                eventos_perf=eventos,
            )
            if reg is not None:
                filas_chivas_mids.append(reg)
                if pid == OSO_FOTMOB_ID:
                    oso_minutos = reg["minutos"]
                    oso_titular_flag = titular_fl
                    filas_oso.append(reg)

        if oso_titular_flag == 1 and oso_minutos > 0:
            oso_estatus = "Titular"
        elif oso_minutos > 0:
            oso_estatus = "Suplente"
        else:
            oso_estatus = "Ausente"

        companero, pareja = detectar_sociedad_mediocampo(
            starters=starters,
            formacion=formacion,
            oso_titular=(oso_estatus == "Titular"),
        )

        filas_partidos.append(
            {
                "match_id": mid,
                "fecha": fecha_mx,
                "torneo_id": tid,
                "fase": fase,
                "jornada": jornada,
                "dt_nombre": dt_nombre,
                "era_dt": era_dt,
                "condicion": condicion,
                "rival": rival,
                "formacion_chivas": formacion,
                "goles_favor": gf,
                "goles_contra": gc,
                **stats_eq,
                "resultado": resultado,
                "puntos": puntos,
                "porteria_cero": 1 if gc == 0 else 0,
                "definido_penales": definido_penales,
                "ganador_penales": ganador_penales,
                "oso_estatus": oso_estatus,
                "oso_on_pitch_flag": 1 if oso_minutos >= 45 else 0,
                "oso_minutos": oso_minutos,
                "companero_pivote": companero,
                "pareja_mediocampo": pareja,
            }
        )

    df_comp = pd.DataFrame(sorted(comps_unicas.values(), key=lambda x: x["orden_cronologico"]))
    df_partidos = pd.DataFrame(filas_partidos).sort_values(["fecha", "match_id"]).reset_index(drop=True)
    # Mantener esquema limpio en fact_oso_match_logs (compatibilidad directa con Etapa 1)
    cols_oso = [c for c in filas_oso[0].keys() if c not in ("player_id", "jugador", "rol_mediocampo", "posicion_id")]
    df_oso = pd.DataFrame(filas_oso)[cols_oso].sort_values(["fecha", "match_id"]).reset_index(drop=True)
    df_chivas_mids = (
        pd.DataFrame(filas_chivas_mids)
        .sort_values(["fecha", "match_id", "minutos"], ascending=[True, True, False])
        .reset_index(drop=True)
    )
    return df_comp, df_partidos, df_oso, df_chivas_mids


def construir_dim_calendario(df_partidos: pd.DataFrame) -> pd.DataFrame:
    """Genera una dimensión calendario continua para habilitar Time Intelligence en DAX."""
    fechas = pd.date_range(start=df_partidos["fecha"].min(), end=df_partidos["fecha"].max(), freq="D")
    filas = []
    for f in fechas:
        anio = f.year
        mes = f.month
        temp = f"{anio}-{str(anio + 1)[-2:]}" if mes >= 7 else f"{anio - 1}-{str(anio)[-2:]}"
        filas.append(
            {
                "fecha": f.strftime("%Y-%m-%d"),
                "anio": anio,
                "mes": mes,
                "nombre_mes": MESES_ES[mes],
                "trimestre": f"T{(mes - 1) // 3 + 1}",
                "dia_semana": DIAS_ES[f.weekday()],
                "temporada_futbol": temp,
            }
        )
    return pd.DataFrame(filas)


def clasificar_perfil_mediocentro(posiciones: list[int]) -> tuple[str | None, int]:
    """
    Determina si el jugador es DM o CM principal (o híbrido con rol secundario DM/CM).
    Excluye extremos puros, carrileros puros, defensas centrales puros y delanteros.
    """
    if not posiciones:
        return None, 0
    pos_principal = posiciones[0]
    if pos_principal in DM_CODES:
        return "DM", 0
    if pos_principal in CM_CODES:
        return "CM", 0
    if pos_principal in HIBRIDOS_CODES and len(posiciones) > 1:
        pos_sec = posiciones[1]
        if pos_sec in DM_CODES:
            return "DM", 1
        if pos_sec in CM_CODES:
            return "CM", 1
    return None, 0


def calcular_indices_y_arquetipo(df: pd.DataFrame, sufijo_pct: str = "_pct_rank") -> pd.DataFrame:
    """
    Calcula los subíndices y el Índice de Ancla Global (50% Trabajo Físico / 50% Equilibrio y Pase)
    así como el Índice de Mediocentro Completo (incluyendo progresión ofensiva).
    """
    df = df.copy()
    faltas_inv = 100.0 - df[f"faltas_cometidas_per90{sufijo_pct}"]

    df["score_trabajo_fisico"] = (
        0.35 * df[f"entradas_per90{sufijo_pct}"]
        + 0.30 * df[f"intercepciones_per90{sufijo_pct}"]
        + 0.20 * df[f"acciones_defensivas_per90{sufijo_pct}"]
        + 0.15 * df[f"recuperaciones_per90{sufijo_pct}"]
    ).round(1)

    df["score_equilibrio_pase"] = (
        0.45 * df[f"pases_cmp_pct{sufijo_pct}"]
        + 0.25 * df[f"pases_precisos_per90{sufijo_pct}"]
        + 0.15 * df[f"balones_largos_pct{sufijo_pct}"].fillna(50.0)
        + 0.15 * faltas_inv
    ).round(1)

    df["score_progresion_ofensiva"] = (
        0.35 * df[f"ocasiones_creadas_per90{sufijo_pct}"]
        + 0.30 * df[f"xa_per90{sufijo_pct}"]
        + 0.20 * df[f"regates_exitosos_per90{sufijo_pct}"]
        + 0.15 * df[f"recuperaciones_ultimo_tercio_per90{sufijo_pct}"]
    ).round(1)

    df["indice_ancla_global"] = (
        0.50 * df["score_trabajo_fisico"] + 0.50 * df["score_equilibrio_pase"]
    ).round(1)

    df["indice_mediocentro_completo"] = (
        0.40 * df["score_trabajo_fisico"]
        + 0.35 * df["score_equilibrio_pase"]
        + 0.25 * df["score_progresion_ofensiva"]
    ).round(1)

    def _etiquetar(row: pd.Series) -> str:
        fis = row["score_trabajo_fisico"]
        eq = row["score_equilibrio_pase"]
        prog = row["score_progresion_ofensiva"]
        if pd.isna(fis) or pd.isna(eq):
            return "Sin Calificar"
        if fis >= 65 and eq >= 55 and prog < 50:
            return "Ancla Puro"
        if fis >= 60 and eq >= 60 and prog >= 50:
            return "Pivote Completo / Élite"
        if prog >= 65 and fis < 55:
            return "Interior Creativo / Ofensivo"
        if eq >= 65 and fis < 55:
            return "Organizador / Regista"
        if fis >= 60:
            return "Recuperador Físico"
        return "Mediocentro de Rotación"

    df["arquetipo_tactico"] = df.apply(_etiquetar, axis=1)
    return df


def construir_benchmarking_ligamx() -> pd.DataFrame:
    """Construye la tabla por torneo de mediocentros (DM y CM) en Liga MX con percentiles."""
    orden_torneos = ["LMX_AP24", "LMX_CL25", "LMX_AP25", "LMX_CL26", "LMX_AP26"]
    carpetas = sorted(
        [p for p in LIGAMX_RAW_DIR.iterdir() if p.is_dir()],
        key=lambda p: orden_torneos.index(p.name),
    )

    # Mapa exacto de archivo JSON -> (col_StatValue, col_SubStatValue)
    mapa_archivos: dict[str, tuple[str, str | None]] = {
        "rating.json": ("rating", None),
        "accurate_pass.json": ("pases_precisos_per90", "pases_cmp_pct"),
        "accurate_long_balls.json": ("balones_largos_per90", "balones_largos_pct"),
        "lbp_total.json": ("pases_rompe_lineas_per90", None),
        "total_att_assist.json": ("ocasiones_creadas_total", "ocasiones_creadas_per90"),
        "big_chance_created.json": ("grandes_ocasiones_creadas", "asistencias_total"),
        "expected_assists_per_90.json": ("xa_per90", None),
        "expected_goals_per_90.json": ("xg_per90", None),
        "goals_per_90.json": ("goles_per90", None),
        "won_contest.json": ("regates_exitosos_per90", "regates_pct"),
        "defensive_contributions.json": ("acciones_defensivas_per90", None),
        "total_tackle.json": ("entradas_per90", None),
        "interception.json": ("intercepciones_per90", None),
        "effective_clearance.json": ("despejes_per90", None),
        "outfielder_block.json": ("bloqueos_per90", None),
        "ball_recovery.json": ("recuperaciones_per90", None),
        "poss_won_att_3rd.json": ("recuperaciones_ultimo_tercio_per90", None),
        "fouls.json": ("faltas_cometidas_per90", None),
        "yellow_card.json": ("tarjetas_amarillas", None),
        "red_card.json": ("tarjetas_rojas", None),
    }

    columnas_cero_si_calificado = {
        "pases_precisos_per90",
        "balones_largos_per90",
        "ocasiones_creadas_total",
        "ocasiones_creadas_per90",
        "grandes_ocasiones_creadas",
        "asistencias_total",
        "xa_per90",
        "xg_per90",
        "goles_per90",
        "regates_exitosos_per90",
        "acciones_defensivas_per90",
        "entradas_per90",
        "intercepciones_per90",
        "despejes_per90",
        "bloqueos_per90",
        "recuperaciones_per90",
        "recuperaciones_ultimo_tercio_per90",
        "faltas_cometidas_per90",
        "tarjetas_amarillas",
        "tarjetas_rojas",
    }

    todas_filas: list[pd.DataFrame] = []

    for carpeta in carpetas:
        manifest = leer_json(carpeta / "manifest.json")
        torneo_id = manifest["torneo_id"]
        era_dt = manifest["era_dt"]
        disponibles = {c["archivo"] for c in manifest["categorias_disponibles"]}

        mins_json = leer_json(carpeta / "mins_played.json")
        base_list = mins_json.get("TopLists", [{}])[0].get("StatList", [])

        stats_por_archivo: dict[str, dict[str, tuple[float | None, float | None]]] = {}
        for archivo in disponibles:
            if archivo == "mins_played.json" or archivo not in mapa_archivos:
                continue
            d_cat = leer_json(carpeta / archivo)
            sl = d_cat.get("TopLists", [{}])[0].get("StatList", [])
            stats_por_archivo[archivo] = {
                str(r["ParticiantId"]): (r.get("StatValue"), r.get("SubStatValue"))
                for r in sl
                if r.get("ParticiantId") is not None
            }

        # Solo jugadores incluidos en las tablas por 90 min oficiales de FotMob
        calificados_per90 = set(stats_por_archivo.get("accurate_pass.json", {}).keys())

        filas_torneo: list[dict[str, Any]] = []
        for jug in base_list:
            pid = str(jug.get("ParticiantId", ""))
            minutos = int(jug.get("MinutesPlayed") or 0)
            if minutos < 450 or pid not in calificados_per90:
                continue
            posiciones = jug.get("Positions") or []
            perfil, rol_hibrido = clasificar_perfil_mediocentro(posiciones)
            if perfil is None:
                continue

            # Unificar IDs partidos por cambio de catálogo en LMX_AP26 (ej. Franco Romero)
            pid_canonico = {"833581": "1203838"}.get(pid, pid)
            equipo_raw = jug.get("TeamName", "")
            equipo_norm = "CF América" if equipo_raw == "América" else equipo_raw

            es_oso = 1 if pid_canonico == OSO_FOTMOB_ID else 0
            nombre = 'Fernando "Oso" González' if es_oso else jug.get("ParticipantName", "")

            fila: dict[str, Any] = {
                "player_torneo_id": f"{pid_canonico}_{torneo_id}",
                "player_id": pid_canonico,
                "jugador": nombre,
                "equipo": equipo_norm,
                "torneo_id": torneo_id,
                "era_dt": era_dt,
                "posicion_perfil": perfil,
                "rol_hibrido": rol_hibrido,
                "partidos_jugados": int(jug.get("MatchesPlayed") or 0),
                "minutos": minutos,
                "nineties": round(minutos / 90.0, 2),
                "cumple_450_min": 1,
                "cumple_900_min": 1 if minutos >= 900 else 0,
                "es_oso_gonzalez": es_oso,
            }

            for archivo, (col_main, col_sub) in mapa_archivos.items():
                if archivo not in disponibles:
                    fila[col_main] = np.nan
                    if col_sub:
                        fila[col_sub] = np.nan
                    continue

                registro = stats_por_archivo.get(archivo, {}).get(pid)
                if registro is not None:
                    fila[col_main] = float(registro[0]) if registro[0] is not None else np.nan
                    if col_sub:
                        fila[col_sub] = float(registro[1]) if registro[1] is not None else np.nan
                else:
                    fila[col_main] = 0.0 if col_main in columnas_cero_si_calificado else np.nan
                    if col_sub:
                        fila[col_sub] = 0.0 if col_sub in columnas_cero_si_calificado else np.nan

            fila["tkl_plus_int_per90"] = round(
                float(fila["entradas_per90"] or 0.0) + float(fila["intercepciones_per90"] or 0.0),
                2,
            )
            filas_torneo.append(fila)

        df_t = pd.DataFrame(filas_torneo)
        metricas_pct = [
            "rating",
            "pases_precisos_per90",
            "pases_cmp_pct",
            "balones_largos_pct",
            "ocasiones_creadas_per90",
            "xa_per90",
            "regates_exitosos_per90",
            "acciones_defensivas_per90",
            "entradas_per90",
            "intercepciones_per90",
            "tkl_plus_int_per90",
            "recuperaciones_per90",
            "recuperaciones_ultimo_tercio_per90",
            "bloqueos_per90",
            "despejes_per90",
            "faltas_cometidas_per90",
        ]
        for met in metricas_pct:
            df_t[f"{met}_pct_rank"] = (
                df_t[met].rank(pct=True, method="average") * 100.0
            ).round(1)

        df_t = calcular_indices_y_arquetipo(df_t, sufijo_pct="_pct_rank")
        todas_filas.append(df_t)

    return pd.concat(todas_filas, ignore_index=True)


def construir_agg_top_mediocentros(df_ligamx: pd.DataFrame) -> pd.DataFrame:
    """
    Construye el ranking acumulado ponderado por minutos para comparar al 'Oso'
    contra el universo Top 50+ de mediocentros de la Liga MX en tres alcances:
      1) 'Era Milito (Ap25-Ap26)' (>= 900 min acumulados)
      2) 'Pre-Milito (Ap24-Cl25)' (>= 600 min acumulados)
      3) 'Global (Ap24-Ap26)' (>= 1350 min acumulados)
    """
    metricas_ponderadas = [
        "rating",
        "pases_precisos_per90",
        "pases_cmp_pct",
        "balones_largos_per90",
        "balones_largos_pct",
        "ocasiones_creadas_per90",
        "xa_per90",
        "xg_per90",
        "goles_per90",
        "regates_exitosos_per90",
        "acciones_defensivas_per90",
        "entradas_per90",
        "intercepciones_per90",
        "tkl_plus_int_per90",
        "recuperaciones_per90",
        "recuperaciones_ultimo_tercio_per90",
        "bloqueos_per90",
        "despejes_per90",
        "faltas_cometidas_per90",
    ]

    alcances = [
        ("Era Milito (Ap25-Ap26)", df_ligamx[df_ligamx["era_dt"] == "Era Milito"], 900),
        ("Pre-Milito (Ap24-Cl25)", df_ligamx[df_ligamx["era_dt"] == "Pre-Milito"], 600),
        ("Global (Ap24-Ap26)", df_ligamx, 1350),
    ]

    orden_torneo = {
        "LMX_AP24": 1,
        "LMX_CL25": 2,
        "LMX_AP25": 3,
        "LMX_CL26": 4,
        "LMX_AP26": 5,
    }
    bloques: list[pd.DataFrame] = []
    for nombre_alcance, sub_df, min_umbral in alcances:
        agrupado: list[dict[str, Any]] = []
        for pid, grp in sub_df.groupby("player_id"):
            min_tot = int(grp["minutos"].sum())
            if min_tot < min_umbral:
                continue

            grp_ord = grp.assign(_ord=grp["torneo_id"].map(orden_torneo).fillna(99)).sort_values("_ord")
            fila: dict[str, Any] = {
                "player_alcance_id": f"{pid}_{nombre_alcance}",
                "alcance": nombre_alcance,
                "player_id": pid,
                "jugador": grp_ord["jugador"].iloc[-1],
                "ultimo_equipo": grp_ord["equipo"].iloc[-1],
                "posicion_perfil": grp_ord["posicion_perfil"].mode().iloc[0],
                "torneos_calificados": len(grp),
                "partidos_jugados": int(grp["partidos_jugados"].sum()),
                "minutos_totales": min_tot,
                "nineties_totales": round(min_tot / 90.0, 2),
                "es_oso_gonzalez": int(grp["es_oso_gonzalez"].max()),
            }
            for met in metricas_ponderadas:
                validos = grp[grp[met].notna()]
                if validos.empty or validos["minutos"].sum() == 0:
                    fila[met] = np.nan
                else:
                    fila[met] = round(
                        float(np.average(validos[met], weights=validos["minutos"])), 2
                    )
            agrupado.append(fila)

        df_alc = pd.DataFrame(agrupado)
        for met in metricas_ponderadas:
            df_alc[f"{met}_pct_rank"] = (
                df_alc[met].rank(pct=True, method="average") * 100.0
            ).round(1)

        df_alc = calcular_indices_y_arquetipo(df_alc, sufijo_pct="_pct_rank")
        df_alc["ranking_ancla"] = (
            df_alc["indice_ancla_global"].rank(ascending=False, method="min").astype(int)
        )
        df_alc["ranking_completo"] = (
            df_alc["indice_mediocentro_completo"].rank(ascending=False, method="min").astype(int)
        )
        df_alc["en_top_50_ancla"] = (df_alc["ranking_ancla"] <= 50).astype(int)
        df_alc = df_alc.sort_values("ranking_ancla").reset_index(drop=True)
        bloques.append(df_alc)

    return pd.concat(bloques, ignore_index=True)


def ejecutar_pruebas_calidad(
    df_cal: pd.DataFrame,
    df_comp: pd.DataFrame,
    df_partidos: pd.DataFrame,
    df_oso: pd.DataFrame,
    df_chivas_mids: pd.DataFrame,
    df_ligamx: pd.DataFrame,
    df_agg_top: pd.DataFrame,
) -> None:
    """Valida integridad referencial, llaves únicas, rangos válidos y reconciliación."""
    assert df_cal["fecha"].is_unique, "Duplicados en dim_calendario.fecha"
    assert df_comp["torneo_id"].is_unique, "Duplicados en dim_competencias.torneo_id"
    assert df_partidos["match_id"].is_unique, "Duplicados en fact_chivas_partidos.match_id"
    assert df_oso["match_id"].is_unique, "Duplicados en fact_oso_match_logs.match_id"
    assert not df_chivas_mids.duplicated(["match_id", "player_id"]).any(), "Duplicados en logs Chivas"
    assert df_ligamx["player_torneo_id"].is_unique, "Duplicados en fact_ligamx_mediocentros"
    assert df_agg_top["player_alcance_id"].is_unique, "Duplicados en agg_ligamx_top_mediocentros"

    assert set(df_partidos["torneo_id"]).issubset(set(df_comp["torneo_id"])), "FK torneo_id rota"
    assert set(df_partidos["fecha"]).issubset(set(df_cal["fecha"])), "FK fecha rota en partidos"
    assert set(df_oso["match_id"]).issubset(set(df_partidos["match_id"])), "FK match_id rota en Oso"
    assert set(df_chivas_mids["match_id"]).issubset(set(df_partidos["match_id"])), "FK rota logs Chivas"
    assert set(df_ligamx["torneo_id"]).issubset(set(df_comp["torneo_id"])), "FK torneo_id rota en LigaMX"

    assert (df_partidos["oso_minutos"].between(0, 125)).all(), "Minutos fuera de rango en partidos"
    assert (df_oso["minutos"].between(1, 125)).all(), "Minutos inválidos en logs del Oso"
    assert (df_partidos["puntos"].isin([0, 1, 3])).all(), "Puntos fuera de {0, 1, 3}"
    assert df_ligamx["pases_cmp_pct"].notna().all(), "Registros sin métricas /90 en fact_ligamx_mediocentros"

    con_minutos = set(df_partidos.loc[df_partidos["oso_minutos"] > 0, "match_id"])
    en_logs = set(df_oso["match_id"])
    assert con_minutos == en_logs, f"Desfase entre partidos con Oso > 0m y fact_oso_match_logs: {con_minutos ^ en_logs}"

    print("QA DE DATOS SUPERADO:")
    print(f"  - dim_calendario: {len(df_cal)} días ({df_cal['fecha'].min()} a {df_cal['fecha'].max()})")
    print(f"  - dim_competencias: {len(df_comp)} torneos")
    print(f"  - fact_chivas_partidos: {len(df_partidos)} partidos (Pre-Milito={(df_partidos['era_dt']=='Pre-Milito').sum()}, Era Milito={(df_partidos['era_dt']=='Era Milito').sum()})")
    print(f"  - fact_oso_match_logs: {len(df_oso)} partidos con participación del Oso")
    print(f"  - fact_chivas_mediocentros_logs: {len(df_chivas_mids)} registros de mediocentros de Chivas")
    print(f"  - fact_ligamx_mediocentros: {len(df_ligamx)} registros calificados (>=450m y datos /90 completos)")
    for alc, sub in df_agg_top.groupby("alcance"):
        print(f"  - agg_ligamx_top_mediocentros [{alc}]: {len(sub)} mediocentros calificados")


def persistir_sqlite_y_vistas(
    df_cal: pd.DataFrame,
    df_comp: pd.DataFrame,
    df_partidos: pd.DataFrame,
    df_oso: pd.DataFrame,
    df_chivas_mids: pd.DataFrame,
    df_ligamx: pd.DataFrame,
    df_agg_top: pd.DataFrame,
) -> None:
    """Guarda todas las tablas en SQLite y crea vistas analíticas con CTEs y Window Functions."""
    if DB_PATH.exists():
        DB_PATH.unlink()

    with sqlite3.connect(DB_PATH) as conn:
        df_cal.to_sql("dim_calendario", conn, index=False, if_exists="replace")
        df_comp.to_sql("dim_competencias", conn, index=False, if_exists="replace")
        df_partidos.to_sql("fact_chivas_partidos", conn, index=False, if_exists="replace")
        df_oso.to_sql("fact_oso_match_logs", conn, index=False, if_exists="replace")
        df_chivas_mids.to_sql("fact_chivas_mediocentros_logs", conn, index=False, if_exists="replace")
        df_ligamx.to_sql("fact_ligamx_mediocentros", conn, index=False, if_exists="replace")
        df_agg_top.to_sql("agg_ligamx_top_mediocentros", conn, index=False, if_exists="replace")

        conn.executescript(
            """
            CREATE INDEX idx_partidos_fecha ON fact_chivas_partidos(fecha);
            CREATE INDEX idx_partidos_torneo ON fact_chivas_partidos(torneo_id);
            CREATE INDEX idx_oso_match ON fact_oso_match_logs(match_id);
            CREATE INDEX idx_chivas_mids ON fact_chivas_mediocentros_logs(player_id, era_dt);
            CREATE INDEX idx_ligamx_torneo ON fact_ligamx_mediocentros(torneo_id, es_oso_gonzalez);

            CREATE VIEW vw_chivas_rolling_5g AS
            SELECT
                p.match_id,
                p.fecha,
                p.torneo_id,
                c.competencia,
                p.era_dt,
                p.dt_nombre,
                p.rival,
                p.oso_estatus,
                p.oso_minutos,
                p.pareja_mediocampo,
                p.puntos,
                p.goles_favor,
                p.goles_contra,
                p.xga_contra,
                ROUND(AVG(p.puntos) OVER (
                    PARTITION BY p.era_dt
                    ORDER BY p.fecha, p.match_id
                    ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
                ), 2) AS ppp_rolling_5g,
                ROUND(AVG(p.goles_contra) OVER (
                    PARTITION BY p.era_dt
                    ORDER BY p.fecha, p.match_id
                    ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
                ), 2) AS gc_rolling_5g,
                ROUND(AVG(p.xga_contra) OVER (
                    PARTITION BY p.era_dt
                    ORDER BY p.fecha, p.match_id
                    ROWS BETWEEN 4 PRECEDING AND CURRENT ROW
                ), 2) AS xga_rolling_5g
            FROM fact_chivas_partidos p
            JOIN dim_competencias c ON p.torneo_id = c.torneo_id;

            CREATE VIEW vw_resumen_era_on_off AS
            WITH base AS (
                SELECT
                    era_dt,
                    oso_estatus,
                    COUNT(*) AS partidos,
                    SUM(oso_minutos) AS minutos_oso,
                    SUM(puntos) AS puntos_totales,
                    SUM(goles_favor) AS gf_totales,
                    SUM(goles_contra) AS gc_totales,
                    SUM(porteria_cero) AS porterias_cero,
                    COUNT(xga_contra) AS partidos_con_xg,
                    AVG(xg_favor) AS xg_promedio,
                    AVG(xga_contra) AS xga_promedio
                FROM fact_chivas_partidos
                GROUP BY era_dt, oso_estatus
            )
            SELECT
                era_dt,
                oso_estatus,
                partidos,
                minutos_oso,
                ROUND(1.0 * puntos_totales / partidos, 2) AS ppp,
                ROUND(1.0 * gf_totales / partidos, 2) AS gf_por_partido,
                ROUND(1.0 * gc_totales / partidos, 2) AS gc_por_partido,
                partidos_con_xg,
                ROUND(xg_promedio, 2) AS xg_por_partido,
                ROUND(xga_promedio, 2) AS xga_por_partido,
                ROUND(100.0 * porterias_cero / partidos, 1) AS pct_porteria_cero
            FROM base;

            CREATE VIEW vw_sinergia_doble_pivote AS
            SELECT
                era_dt,
                pareja_mediocampo,
                COUNT(*) AS partidos,
                ROUND(AVG(puntos), 2) AS ppp,
                ROUND(AVG(goles_favor), 2) AS gf_por_partido,
                ROUND(AVG(goles_contra), 2) AS gc_por_partido,
                ROUND(AVG(xga_contra), 2) AS xga_por_partido,
                ROUND(100.0 * AVG(porteria_cero), 1) AS pct_porteria_cero
            FROM fact_chivas_partidos
            GROUP BY era_dt, pareja_mediocampo
            ORDER BY era_dt DESC, partidos DESC;

            -- Vista 4: Comparativa ponderada intra-Chivas de mediocentros
            CREATE VIEW vw_chivas_mediocentros_resumen AS
            SELECT
                era_dt,
                jugador,
                rol_mediocampo,
                COUNT(*) AS partidos_jugados,
                SUM(titular) AS titularidades,
                SUM(minutos) AS minutos_totales,
                ROUND(90.0 * SUM(tkl_total) / SUM(minutos), 2) AS tkl_per90,
                ROUND(90.0 * SUM(intercepciones) / SUM(minutos), 2) AS int_per90,
                ROUND(90.0 * SUM(tkl_plus_int) / SUM(minutos), 2) AS tkl_plus_int_per90,
                ROUND(90.0 * SUM(acciones_defensivas) / SUM(minutos), 2) AS acc_def_per90,
                ROUND(90.0 * SUM(recuperaciones) / SUM(minutos), 2) AS recup_per90,
                ROUND(100.0 * SUM(duelos_terrestres_ganados) / NULLIF(SUM(duelos_terrestres_totales), 0), 1) AS duelos_terr_pct,
                ROUND(100.0 * SUM(duelos_aereos_ganados) / NULLIF(SUM(duelos_aereos_totales), 0), 1) AS duelos_aer_pct,
                ROUND(100.0 * SUM(pases_cmp) / NULLIF(SUM(pases_att), 0), 1) AS pases_cmp_pct,
                ROUND(90.0 * SUM(pases_ultimo_tercio) / SUM(minutos), 2) AS pases_ult_tercio_per90,
                ROUND(100.0 * SUM(balones_largos_cmp) / NULLIF(SUM(balones_largos_att), 0), 1) AS balones_largos_pct,
                ROUND(90.0 * SUM(ocasiones_creadas) / SUM(minutos), 2) AS ocasiones_creadas_per90,
                ROUND(90.0 * SUM(faltas_cometidas) / SUM(minutos), 2) AS faltas_per90,
                ROUND(AVG(rating), 2) AS rating_prom
            FROM fact_chivas_mediocentros_logs
            GROUP BY era_dt, jugador, rol_mediocampo
            HAVING SUM(minutos) >= 180
            ORDER BY era_dt DESC, minutos_totales DESC;
            """
        )


def exportar_csv_star_schema(
    df_cal: pd.DataFrame,
    df_comp: pd.DataFrame,
    df_partidos: pd.DataFrame,
    df_oso: pd.DataFrame,
    df_chivas_mids: pd.DataFrame,
    df_ligamx: pd.DataFrame,
    df_agg_top: pd.DataFrame,
) -> None:
    """Exporta las tablas conformadas a CSV UTF-8-SIG para Power BI."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    salidas = {
        "dim_calendario.csv": df_cal,
        "dim_competencias.csv": df_comp,
        "fact_chivas_partidos.csv": df_partidos,
        "fact_oso_match_logs.csv": df_oso,
        "fact_chivas_mediocentros_logs.csv": df_chivas_mids,
        "fact_ligamx_mediocentros.csv": df_ligamx,
        "agg_ligamx_top_mediocentros.csv": df_agg_top,
    }
    for nombre, df in salidas.items():
        df.to_csv(PROCESSED_DIR / nombre, index=False, encoding="utf-8-sig")


def main() -> None:
    df_comp, df_partidos, df_oso, df_chivas_mids = construir_tablas_partidos_y_chivas_logs()
    df_cal = construir_dim_calendario(df_partidos)
    df_ligamx = construir_benchmarking_ligamx()
    df_agg_top = construir_agg_top_mediocentros(df_ligamx)

    ejecutar_pruebas_calidad(
        df_cal, df_comp, df_partidos, df_oso, df_chivas_mids, df_ligamx, df_agg_top
    )
    persistir_sqlite_y_vistas(
        df_cal, df_comp, df_partidos, df_oso, df_chivas_mids, df_ligamx, df_agg_top
    )
    exportar_csv_star_schema(
        df_cal, df_comp, df_partidos, df_oso, df_chivas_mids, df_ligamx, df_agg_top
    )
    print(f"\nBase SQLite actualizada en: {DB_PATH}")
    print(f"Tablas Star Schema exportadas en: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
