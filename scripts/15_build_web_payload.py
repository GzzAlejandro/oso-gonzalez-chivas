"""
Stage 01 (`01_payload`): Genera el payload JSON + JS determinista para la app web
de "El Ancla de Milito" replicando las fórmulas DAX de `_Medidas_DAX.tmdl`.

Solo utiliza librería estándar de Python.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
WEB_DIR = BASE_DIR / "web"
STAGE_OUT_DIR = WEB_DIR / "stages" / "01_payload" / "output"
WEB_DATA_DIR = WEB_DIR / "data"

OSO_ID = "430764"

CLUB_TEAM_IDS: dict[str, str] = {
    "Chivas": "7807",
    "Monterrey": "7849",
    "Toluca": "6618",
    "CF América": "6576",
    "Cruz Azul": "6578",
    "Tigres": "8561",
    "Pumas": "1946",
    "Santos Laguna": "7857",
    "Atlas": "6577",
    "Puebla": "7847",
    "León": "1841",
    "Pachuca": "7848",
    "Necaxa": "1842",
    "Querétaro FC": "1943",
    "Atlético de San Luis": "6358",
    "Tijuana": "162418",
    "FC Juárez": "649424",
    "Mazatlán FC": "1170234",
    "Atlante": "1942",
    "CD Tapatío": "162404",
    "CD Tapatío / Chivas": "162404",
    "Dorados de Sinaloa": "2034",
}


def norm_club_key(name: str) -> str:
    s = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode("ascii")
    return " ".join(s.lower().strip().split())


CLUB_NORM_IDS: dict[str, str] = {norm_club_key(k): v for k, v in CLUB_TEAM_IDS.items()}


def resolve_team_id(name: str) -> str:
    return CLUB_TEAM_IDS.get(name) or CLUB_NORM_IDS.get(norm_club_key(name), "")

ZONA_15_NOMBRES: dict[str, str] = {
    "S1_1": "Salida Izquierda",
    "S1_2": "Área Propia",
    "S1_3": "Salida Derecha",
    "S2_1": "Interior Def. Izq.",
    "S2_2": "Base Central Propia",
    "S2_3": "Interior Def. Der.",
    "S3_1": "Medular Izquierda",
    "S3_2": "Círculo Central / Ancla",
    "S3_3": "Medular Derecha",
    "S4_1": "Tres Cuartos Izq.",
    "S4_2": "Zona 14 Ofensiva",
    "S4_3": "Tres Cuartos Der.",
    "S5_1": "Extremo Izquierdo",
    "S5_2": "Área Rival",
    "S5_3": "Extremo Derecho",
}

ALCANCE_MAP: dict[str, str] = {
    "Era Milito": "Era Milito (Ap25-Ap26)",
    "Pre-Milito": "Pre-Milito (Ap24-Cl25)",
    "Global": "Global (Ap24-Ap26)",
}


def read_csv_rows(filename: str) -> list[dict[str, str]]:
    path = PROCESSED_DIR / filename
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def to_float(val: str | None) -> float | None:
    if val is None:
        return None
    s = val.strip()
    if s == "" or s.lower() in {"nan", "null", "none"}:
        return None
    n = float(s)
    if math.isnan(n) or math.isinf(n):
        return None
    return n


def to_int(val: str | None) -> int | None:
    n = to_float(val)
    return int(round(n)) if n is not None else None


def rnd(val: float | None, digits: int = 2) -> float | None:
    if val is None:
        return None
    if math.isnan(val) or math.isinf(val):
        return None
    return round(val, digits)


def safe_div(num: float, den: float) -> float | None:
    if den == 0:
        return None
    return num / den


def compute_panel1_slice(
    scope_key: str,
    label: str,
    alcance_radar: str,
    oso_logs: list[dict[str, str]],
    heatmap_rows: list[dict[str, str]],
    partidos_rows: list[dict[str, str]],
    agg_top: list[dict[str, str]],
    fact_lmx: list[dict[str, str]],
    radar_rows: list[dict[str, str]],
    diag_rows: list[dict[str, str]],
    torneo_id: str | None = None,
) -> dict[str, Any]:
    active_logs = [r for r in oso_logs if (to_float(r["minutos"]) or 0) > 0]
    pj = len(active_logs)
    titularidades = sum(1 for r in active_logs if to_int(r["titular"]) == 1)
    pct_tit = safe_div(titularidades * 100.0, pj)
    minutos_totales = sum(to_float(r["minutos"]) or 0.0 for r in active_logs)

    ratings = [to_float(r["rating"]) for r in active_logs]
    valid_ratings = [x for x in ratings if x is not None]
    rating_fotmob = safe_div(sum(valid_ratings), len(valid_ratings))

    def rate_per90(col: str) -> float | None:
        num = 0.0
        mins = 0.0
        for r in active_logs:
            v = to_float(r[col])
            m = to_float(r["minutos"]) or 0.0
            if v is not None and m > 0:
                num += v
                mins += m
        return safe_div(num * 90.0, mins)

    def pct_ratio(col_num: str, col_den: str) -> float | None:
        num = sum(to_float(r[col_num]) or 0.0 for r in active_logs)
        den = sum(to_float(r[col_den]) or 0.0 for r in active_logs)
        res = safe_div(num * 100.0, den)
        return res

    tkl_int_90 = rate_per90("tkl_plus_int")
    entradas_90 = rate_per90("tkl_total")
    intercepciones_90 = rate_per90("intercepciones")
    acc_def_90 = rate_per90("acciones_defensivas")
    recup_90 = rate_per90("recuperaciones")
    pases_cmp_90 = rate_per90("pases_cmp")
    pct_pase = pct_ratio("pases_cmp", "pases_att")
    pct_pase_largo = pct_ratio("balones_largos_cmp", "balones_largos_att")
    ocasiones_90 = rate_per90("ocasiones_creadas")
    pases_ultimo_tercio_90 = rate_per90("pases_ultimo_tercio")
    despejes_bloqueos_90 = safe_div(
        sum((to_float(r["despejes"]) or 0.0) + (to_float(r["bloqueos"]) or 0.0) for r in active_logs) * 90.0,
        minutos_totales,
    )
    faltas_recibidas_90 = rate_per90("faltas_recibidas")
    faltas_90 = safe_div(
        sum(to_float(r["faltas_cometidas"]) or 0.0 for r in active_logs) * 90.0,
        minutos_totales,
    )
    amarillas = sum(to_int(r["amarillas"]) or 0 for r in active_logs)
    rojas = sum(to_int(r["rojas"]) or 0 for r in active_logs)

    terr_w = sum(to_float(r["duelos_terrestres_ganados"]) or 0.0 for r in active_logs)
    terr_t = sum(to_float(r["duelos_terrestres_totales"]) or 0.0 for r in active_logs)
    aer_w = sum(to_float(r["duelos_aereos_ganados"]) or 0.0 for r in active_logs)
    aer_t = sum(to_float(r["duelos_aereos_totales"]) or 0.0 for r in active_logs)
    duel_w = terr_w + aer_w
    duel_t = terr_t + aer_t
    duelos_terrestres_pct = safe_div(terr_w * 100.0, terr_t)
    duelos_aereos_pct = safe_div(aer_w * 100.0, aer_t)
    duelos_totales_pct = safe_div(duel_w * 100.0, duel_t)

    # Índice Ancla + métricas complementarias Liga MX (agg_ligamx_top_mediocentros / fact_ligamx)
    indice_val = None
    rank_ancla = None
    universo_ancla = None
    ancla_scope_label = label
    oso_agg_row: dict[str, str] | None = None

    if torneo_id:
        pool_t = [
            r for r in fact_lmx
            if r["torneo_id"] == torneo_id and to_int(r["cumple_900_min"]) == 1
        ]
        # Si cumple < 900 en torneo corto, revisar todo el torneo filtrado
        if not any(r["player_id"] == OSO_ID for r in pool_t):
            pool_t = [
                r for r in fact_lmx
                if r["torneo_id"] == torneo_id and to_int(r["cumple_450_min"]) == 1
            ]
        pool_sorted = sorted(
            pool_t,
            key=lambda r: to_float(r["indice_ancla_global"]) or -1.0,
            reverse=True,
        )
        for idx, r in enumerate(pool_sorted, start=1):
            if r["player_id"] == OSO_ID:
                indice_val = to_float(r["indice_ancla_global"])
                rank_ancla = idx
                universo_ancla = len(pool_sorted)
                oso_agg_row = r
                break

    if indice_val is None:
        pool_a = [r for r in agg_top if r["alcance"] == alcance_radar]
        universo_ancla = len(pool_a)
        for r in pool_a:
            if r["player_id"] == OSO_ID:
                indice_val = to_float(r["indice_ancla_global"])
                rank_ancla = to_int(r["ranking_ancla"])
                oso_agg_row = r
                if torneo_id:
                    ancla_scope_label = f"Ref. {alcance_radar}"
                break

    if oso_agg_row is None:
        oso_agg_row = next(
            (r for r in agg_top if r["alcance"] == alcance_radar and r["player_id"] == OSO_ID),
            None,
        )

    regates_90 = to_float(oso_agg_row["regates_exitosos_per90"]) if oso_agg_row else None
    recup_ultimo_tercio_90 = to_float(oso_agg_row["recuperaciones_ultimo_tercio_per90"]) if oso_agg_row else None
    xa_90 = to_float(oso_agg_row["xa_per90"]) if oso_agg_row else None

    # Zonas 15 y puntos reales para mapa de calor Sofascore
    oso_hm = [r for r in heatmap_rows if r["player_id"] == OSO_ID]
    zone_counts: Counter[str] = Counter()
    touch_points: list[list[float]] = []
    sum_x = 0.0
    sum_y = 0.0
    for r in oso_hm:
        z = r.get("zona_synoptic_15", "")
        if z:
            zone_counts[z] += 1
        xv = to_float(r.get("x"))
        yv = to_float(r.get("y"))
        if xv is not None and yv is not None:
            touch_points.append([round(xv, 1), round(yv, 1)])
            sum_x += xv
            sum_y += yv

    total_toques = len(touch_points)
    cx = safe_div(sum_x, total_toques)
    cy = safe_div(sum_y, total_toques)
    dispersion = None
    if cx is not None and cy is not None and total_toques > 0:
        sq_dist = sum((pt[0] - cx) ** 2 + (pt[1] - cy) ** 2 for pt in touch_points)
        dispersion = math.sqrt(sq_dist / total_toques)

    zonas_15: list[dict[str, Any]] = []
    for col in range(1, 6):
        for row in range(1, 4):
            zid = f"S{col}_{row}"
            cnt = zone_counts.get(zid, 0)
            pct = safe_div(cnt * 100.0, sum(zone_counts.values())) or 0.0
            zonas_15.append({
                "id": zid,
                "col": col,
                "row": row,
                "nombre": ZONA_15_NOMBRES[zid],
                "toques": cnt,
                "pct": rnd(pct, 2),
            })

    # Radar 8 ejes
    def radar_series(pid: str) -> list[dict[str, Any]]:
        rows = [
            r for r in radar_rows
            if r["alcance"] == alcance_radar and r["player_id"] == pid
        ]
        rows.sort(key=lambda r: to_int(r["orden_eje"]) or 0)
        return [
            {
                "orden": to_int(r["orden_eje"]),
                "eje": r["eje_radar"],
                "valor_real": rnd(to_float(r["valor_real"]), 2),
                "percentil": rnd(to_float(r["percentil_0_100"]), 1),
            }
            for r in rows
        ]

    # Percentiles clave para barras laterales FM
    pct_lookup: dict[str, float] = {}
    if oso_agg_row:
        rank_map = {
            "Pases Precisos / 90": "pases_precisos_per90_pct_rank",
            "Entradas / 90": "entradas_per90_pct_rank",
            "Intercepciones / 90": "intercepciones_per90_pct_rank",
            "Entradas + Interc. / 90": "tkl_plus_int_per90_pct_rank",
            "Acc. Defensivas / 90": "acciones_defensivas_per90_pct_rank",
            "Recuperaciones / 90": "recuperaciones_per90_pct_rank",
            "% Precisión Pase": "pases_cmp_pct_pct_rank",
            "% Pase Largo": "balones_largos_pct_pct_rank",
            "Ocasiones Creadas / 90": "ocasiones_creadas_per90_pct_rank",
            "Regates / 90": "regates_exitosos_per90_pct_rank",
            "Recup. Último Tercio / 90": "recuperaciones_ultimo_tercio_per90_pct_rank",
            "xA / 90": "xa_per90_pct_rank",
            "Faltas Cometidas / 90 (menor=mejor)": "faltas_cometidas_per90_pct_rank",
        }
        for label_k, col_k in rank_map.items():
            pv = to_float(oso_agg_row.get(col_k))
            if pv is not None:
                pct_lookup[label_k] = round(pv, 1)
    for ax in radar_series(OSO_ID):
        if ax["percentil"] is not None:
            pct_lookup[ax["eje"]] = ax["percentil"]
    for dr in diag_rows:
        if dr["alcance"] == alcance_radar:
            pv = to_float(dr["percentil_liga"])
            if pv is not None:
                pct_lookup[dr["metrica"]] = round(pv, 1)

    # Partidos ordenados cronológicamente para Franja de Forma FotMob
    partidos_by_id = {r["match_id"]: r for r in partidos_rows}
    match_logs_out: list[dict[str, Any]] = []
    for r in sorted(active_logs, key=lambda x: x["fecha"]):
        p_info = partidos_by_id.get(r["match_id"], {})
        rival_name = p_info.get("rival", "Rival")
        gf = p_info.get("goles_favor", "")
        gc = p_info.get("goles_contra", "")
        marcador = f"{gf}-{gc}" if gf != "" and gc != "" else "—"
        match_logs_out.append({
            "match_id": r["match_id"],
            "fecha": r["fecha"],
            "jornada": p_info.get("jornada", ""),
            "torneo_id": r["torneo_id"],
            "dt_nombre": p_info.get("dt_nombre", ""),
            "formacion_chivas": p_info.get("formacion_chivas", ""),
            "pareja_mediocampo": p_info.get("pareja_mediocampo", ""),
            "posesion_pct": rnd(to_float(p_info.get("posesion_pct")), 1),
            "xg_favor": rnd(to_float(p_info.get("xg_favor")), 2),
            "xga_contra": rnd(to_float(p_info.get("xga_contra")), 2),
            "rival": rival_name,
            "rival_team_id": resolve_team_id(rival_name),
            "condicion": "Local" if p_info.get("condicion") == "Local" else "Visitante",
            "condicion_corta": "L" if p_info.get("condicion") == "Local" else "V",
            "marcador": marcador,
            "resultado": p_info.get("resultado", ""),
            "minutos": to_int(r["minutos"]),
            "titular": to_int(r["titular"]) == 1,
            "rating": rnd(to_float(r["rating"]), 2),
            "toques": to_int(r["toques"]),
            "pases_cmp": to_int(r["pases_cmp"]),
            "pases_att": to_int(r["pases_att"]),
            "pases_cmp_pct": rnd(to_float(r["pases_cmp_pct"]), 1),
            "pases_ultimo_tercio": to_int(r["pases_ultimo_tercio"]),
            "balones_largos_cmp": to_int(r["balones_largos_cmp"]),
            "balones_largos_att": to_int(r["balones_largos_att"]),
            "balones_largos_pct": rnd(to_float(r["balones_largos_pct"]), 1),
            "ocasiones_creadas": to_int(r["ocasiones_creadas"]),
            "tkl_total": to_int(r["tkl_total"]),
            "intercepciones": to_int(r["intercepciones"]),
            "tkl_plus_int": to_int(r["tkl_plus_int"]),
            "acciones_defensivas": to_int(r["acciones_defensivas"]),
            "recuperaciones": to_int(r["recuperaciones"]),
            "bloqueos": to_int(r["bloqueos"]),
            "despejes": to_int(r["despejes"]),
            "duelos_terrestres_ganados": to_int(r["duelos_terrestres_ganados"]),
            "duelos_terrestres_totales": to_int(r["duelos_terrestres_totales"]),
            "duelos_terrestres_pct": rnd(to_float(r["duelos_terrestres_pct"]), 1),
            "duelos_aereos_ganados": to_int(r["duelos_aereos_ganados"]),
            "duelos_aereos_totales": to_int(r["duelos_aereos_totales"]),
            "duelos_aereos_pct": rnd(to_float(r["duelos_aereos_pct"]), 1),
            "faltas_cometidas": to_int(r["faltas_cometidas"]),
            "faltas_recibidas": to_int(r["faltas_recibidas"]),
            "amarillas": to_int(r["amarillas"]) or 0,
            "rojas": to_int(r["rojas"]) or 0,
        })

    return {
        "scope": scope_key,
        "label": label,
        "alcance_radar": alcance_radar,
        "partidos_chivas_totales": len(partidos_rows),
        "kpis": {
            "pj": pj,
            "pct_titularidad": rnd(pct_tit, 1),
            "titularidades": titularidades,
            "minutos_totales": int(round(minutos_totales)),
            "rating_fotmob": rnd(rating_fotmob, 2),
            "tkl_int_90": rnd(tkl_int_90, 2),
            "entradas_90": rnd(entradas_90, 2),
            "intercepciones_90": rnd(intercepciones_90, 2),
            "acciones_defensivas_90": rnd(acc_def_90, 2),
            "recuperaciones_90": rnd(recup_90, 2),
            "pases_completados_90": rnd(pases_cmp_90, 1),
            "pct_precision_pase": rnd(pct_pase, 1),
            "pct_pase_largo": rnd(pct_pase_largo, 1),
            "pases_ultimo_tercio_90": rnd(pases_ultimo_tercio_90, 1),
            "despejes_bloqueos_90": rnd(despejes_bloqueos_90, 2),
            "duelos_terrestres_pct": rnd(duelos_terrestres_pct, 1),
            "duelos_aereos_pct": rnd(duelos_aereos_pct, 1),
            "duelos_totales_pct": rnd(duelos_totales_pct, 1),
            "faltas_90": rnd(faltas_90, 2),
            "faltas_recibidas_90": rnd(faltas_recibidas_90, 2),
            "amarillas": amarillas,
            "rojas": rojas,
            "ocasiones_creadas_90": rnd(ocasiones_90, 2),
            "regates_90": rnd(regates_90, 2),
            "recup_ultimo_tercio_90": rnd(recup_ultimo_tercio_90, 2),
            "xa_90": rnd(xa_90, 2),
        },
        "indice_ancla": {
            "valor": rnd(indice_val, 1),
            "ranking": rank_ancla,
            "universo": universo_ancla,
            "etiqueta": ancla_scope_label,
        },
        "percentiles": {
            "pases_precisos_90": pct_lookup.get("Pases Precisos / 90"),
            "entradas_90": pct_lookup.get("Entradas / 90"),
            "intercepciones_90": pct_lookup.get("Intercepciones / 90"),
            "tkl_int_90": pct_lookup.get("Entradas + Interc. / 90"),
            "acc_def_90": pct_lookup.get("Acc. Defensivas / 90"),
            "pct_pase": pct_lookup.get("% Precisión Pase"),
            "pct_pase_largo": pct_lookup.get("% Pase Largo"),
            "faltas_90": pct_lookup.get("Faltas Cometidas / 90 (menor=mejor)"),
            "ocasiones_90": pct_lookup.get("Ocasiones Creadas / 90"),
            "recuperaciones_90": pct_lookup.get("Recuperaciones / 90"),
            "regates_90": pct_lookup.get("Regates / 90"),
            "recup_ultimo_tercio_90": pct_lookup.get("Recup. Último Tercio / 90"),
            "xa_90": pct_lookup.get("xA / 90"),
        },
        "zonas_15": zonas_15,
        "mapa_calor": {
            "total_toques": total_toques,
            "centroide_x": rnd(cx, 1),
            "centroide_y": rnd(cy, 1),
            "radio_dispersion_m": rnd(dispersion, 1),
            "points": touch_points,
        },
        "radar": {
            "oso": radar_series(OSO_ID),
            "mediana_top50": radar_series("0"),
            "elite_top5": radar_series("-1"),
        },
        "match_logs": match_logs_out,
    }


SITUACION_LABELS: dict[str, str] = {
    "RegularPlay": "Juego Abierto",
    "FromCorner": "Tiro de Esquina",
    "FastBreak": "Contragolpe",
    "SetPiece": "Balón Parado",
    "FreeKick": "Tiro Libre",
    "Penalty": "Penal",
    "ThrowInSetPiece": "Saque de Banda",
    "IndividualPlay": "Jugada Individual",
}


def compute_panel2_slice(
    scope_key: str,
    label: str,
    alcance_duplas: str,
    partidos_rows: list[dict[str, str]],
    mc_logs: list[dict[str, str]],
    heatmap_rows: list[dict[str, str]],
    tiros_rows: list[dict[str, str]],
    duplas_rows: list[dict[str, str]],
    zona14_eda: list[dict[str, str]],
    torneo_id: str | None = None,
) -> dict[str, Any]:
    pj = len(partidos_rows)
    ppp = safe_div(sum(to_float(r["puntos"]) or 0.0 for r in partidos_rows), pj)
    xg_vals = [to_float(r["xg_favor"]) for r in partidos_rows if to_float(r["xg_favor"]) is not None]
    xga_vals = [to_float(r["xga_contra"]) for r in partidos_rows if to_float(r["xga_contra"]) is not None]
    pos_vals = [to_float(r["posesion_pct"]) for r in partidos_rows if to_float(r["posesion_pct"]) is not None]
    xg_p = safe_div(sum(xg_vals), len(xg_vals))
    xga_p = safe_div(sum(xga_vals), len(xga_vals))
    xg_diff_p = (xg_p - xga_p) if (xg_p is not None and xga_p is not None) else None
    pos_p = safe_div(sum(pos_vals), len(pos_vals))
    cs_count = sum(to_int(r["porteria_cero"]) or 0 for r in partidos_rows)
    cs_pct = safe_div(cs_count * 100.0, pj)

    v_cnt = sum(1 for r in partidos_rows if r.get("resultado") == "V")
    e_cnt = sum(1 for r in partidos_rows if r.get("resultado") == "E")
    d_cnt = sum(1 for r in partidos_rows if r.get("resultado") == "D")
    record_ved = f"{v_cnt}V-{e_cnt}E-{d_cnt}D"

    # Parejas de mediocampo enriquecidas
    by_pareja: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in partidos_rows:
        by_pareja[r["pareja_mediocampo"]].append(r)

    parejas_list: list[dict[str, Any]] = []
    for p_name, p_rows in by_pareja.items():
        p_pj = len(p_rows)
        p_ppp = safe_div(sum(to_float(x["puntos"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_cs = safe_div(sum(to_int(x["porteria_cero"]) or 0 for x in p_rows) * 100.0, p_pj) or 0.0
        p_xg = safe_div(sum(to_float(x["xg_favor"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_xga = safe_div(sum(to_float(x["xga_contra"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_pos = safe_div(sum(to_float(x["posesion_pct"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_gf = safe_div(sum(to_float(x["goles_favor"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_gc = safe_div(sum(to_float(x["goles_contra"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_tc = safe_div(sum(to_float(x["tiros_contra"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_bcf = safe_div(sum(to_float(x["big_chances_favor"]) or 0.0 for x in p_rows), p_pj) or 0.0
        p_bcc = safe_div(sum(to_float(x["big_chances_contra"]) or 0.0 for x in p_rows), p_pj) or 0.0
        color = "#C8102E" if p_name == "Oso + Omar Govea" else ("#94A3B8" if p_name == "Sin Oso Titular" else "#00205B")
        parejas_list.append({
            "pareja": p_name,
            "pj": p_pj,
            "victorias": sum(1 for x in p_rows if x.get("resultado") == "V"),
            "empates": sum(1 for x in p_rows if x.get("resultado") == "E"),
            "derrotas": sum(1 for x in p_rows if x.get("resultado") == "D"),
            "ppp": rnd(p_ppp, 2),
            "porteria_cero_pct": rnd(p_cs, 1),
            "xg_favor": rnd(p_xg, 2),
            "xga_contra": rnd(p_xga, 2),
            "xg_diff": rnd(p_xg - p_xga, 2),
            "posesion_pct": rnd(p_pos, 1),
            "goles_favor_p": rnd(p_gf, 2),
            "goles_contra_p": rnd(p_gc, 2),
            "tiros_contra_p": rnd(p_tc, 1),
            "big_chances_favor_p": rnd(p_bcf, 2),
            "big_chances_contra_p": rnd(p_bcc, 2),
            "color": color,
        })
    parejas_list.sort(key=lambda x: (x["ppp"] or 0.0, x["pj"]), reverse=True)

    # Duplas Liga MX
    duplas_scope = [r for r in duplas_rows if r["alcance"] == alcance_duplas]
    duplas_out: list[dict[str, Any]] = []
    for r in duplas_scope:
        club = r["club"]
        duplas_out.append({
            "club": club,
            "team_id": CLUB_TEAM_IDS.get(club, ""),
            "es_chivas": to_int(r["es_chivas"]) == 1,
            "jugador_1": r.get("jugador_1", ""),
            "jugador_2": r.get("jugador_2", ""),
            "dupla_nombre": r["dupla_nombre"],
            "dupla_corta": r["dupla_corta"],
            "minutos_combinados": to_int(r["minutos_combinados"]),
            "indice_ancla": rnd(to_float(r["indice_ancla_dupla"]), 1),
            "pases_precisos_90": rnd(to_float(r["pases_precisos_90_dupla"]), 1),
            "pases_cmp_pct": rnd(to_float(r["pases_cmp_pct_dupla"]), 1),
            "tkl_plus_int_90": rnd(to_float(r["tkl_plus_int_90_dupla"]), 2),
            "acciones_defensivas_90": rnd(to_float(r["acciones_defensivas_90_dupla"]), 2),
            "ocasiones_creadas_90": rnd(to_float(r.get("ocasiones_creadas_90_dupla")), 2),
            "ranking_ancla": to_int(r["ranking_ancla_dupla"]),
            "ranking_pases": to_int(r["ranking_pases_dupla"]),
            "ranking_tkl": to_int(r["ranking_tkl_dupla"]),
        })

    # Agregación de mc_logs por jugador para enriquecer mapa_posicional
    mc_agg: dict[str, dict[str, Any]] = {}
    for r in mc_logs:
        jug = r["jugador"]
        mins = to_float(r.get("minutos")) or 0.0
        if mins <= 0:
            continue
        if jug not in mc_agg:
            mc_agg[jug] = {
                "pj": 0,
                "mins": 0.0,
                "pases_cmp": 0.0,
                "pases_att": 0.0,
                "tkl_int": 0.0,
                "acc_def": 0.0,
                "recup": 0.0,
                "toques": 0.0,
                "ratings": [],
            }
        st = mc_agg[jug]
        st["pj"] += 1
        st["mins"] += mins
        st["pases_cmp"] += to_float(r.get("pases_cmp")) or 0.0
        st["pases_att"] += to_float(r.get("pases_att")) or 0.0
        st["tkl_int"] += to_float(r.get("tkl_plus_int")) or 0.0
        st["acc_def"] += to_float(r.get("acciones_defensivas")) or 0.0
        st["recup"] += to_float(r.get("recuperaciones")) or 0.0
        st["toques"] += to_float(r.get("toques")) or 0.0
        rv = to_float(r.get("rating"))
        if rv is not None:
            st["ratings"].append(rv)

    # Mapa posicional de mediocampistas de Chivas
    hm_by_player: dict[str, dict[str, Any]] = {}
    for r in heatmap_rows:
        jug = r["jugador"]
        xv = to_float(r["x"])
        yv = to_float(r["y"])
        if xv is None or yv is None:
            continue
        if jug not in hm_by_player:
            hm_by_player[jug] = {
                "jugador": jug,
                "rol": r["rol_mediocampo"],
                "sx": 0.0,
                "sy": 0.0,
                "n": 0,
            }
        hm_by_player[jug]["sx"] += xv
        hm_by_player[jug]["sy"] += yv
        hm_by_player[jug]["n"] += 1

    mapa_posicional: list[dict[str, Any]] = []
    for jug, agg in hm_by_player.items():
        color = (
            "#C8102E" if "Oso" in jug else (
                "#00205B" if jug == "Omar Govea" else (
                    "#D97706" if jug == "Luis Romo" else "#64748B"
                )
            )
        )
        mstats = mc_agg.get(jug, {})
        mins = mstats.get("mins", 0.0)
        ratings_list = mstats.get("ratings", [])
        mapa_posicional.append({
            "jugador": jug,
            "rol": agg["rol"],
            "toques": agg["n"],
            "x": rnd(agg["sx"] / agg["n"], 1),
            "y": rnd(agg["sy"] / agg["n"], 1),
            "color": color,
            "pj": mstats.get("pj", 0),
            "minutos": int(round(mins)),
            "pases_cmp_90": rnd(safe_div(mstats.get("pases_cmp", 0.0) * 90.0, mins), 1),
            "pases_cmp_pct": rnd(safe_div(mstats.get("pases_cmp", 0.0) * 100.0, mstats.get("pases_att", 0.0)), 1),
            "tkl_int_90": rnd(safe_div(mstats.get("tkl_int", 0.0) * 90.0, mins), 2),
            "acc_def_90": rnd(safe_div(mstats.get("acc_def", 0.0) * 90.0, mins), 2),
            "recuperaciones_90": rnd(safe_div(mstats.get("recup", 0.0) * 90.0, mins), 2),
            "toques_90": rnd(safe_div(mstats.get("toques", 0.0) * 90.0, mins), 1),
            "rating_medio": rnd(safe_div(sum(ratings_list), len(ratings_list)), 2) if ratings_list else None,
        })
    mapa_posicional.sort(key=lambda x: x["toques"], reverse=True)

    # Disparos concedidos (Zona 14 + área) y situaciones ON vs OFF
    rival_shots = [r for r in tiros_rows if r["tipo_tiro"] == "Concedido (Rival)"]
    shots_out: list[dict[str, Any]] = []
    sit_agg: dict[str, dict[str, Any]] = {}
    for idx_shot, r in enumerate(rival_shots):
        xg_v = rnd(to_float(r["xg"]), 3) or 0.0
        xgot_v = rnd(to_float(r.get("xgot")), 3) or 0.0
        is_on = to_int(r["oso_en_cancha_flag"]) == 1
        is_goal = to_int(r.get("es_gol")) == 1 or r.get("resultado_tiro") == "Goal"
        is_blk = to_int(r.get("es_bloqueado")) == 1
        in_box = to_int(r.get("dentro_area")) == 1
        is_z14 = to_int(r["es_zona_14"]) == 1
        sit = r.get("situacion") or "RegularPlay"
        shots_out.append({
            "id": idx_shot,
            "x": rnd(to_float(r["x"]), 1),
            "y": rnd(to_float(r["y"]), 1),
            "xg": xg_v,
            "xgot": xgot_v,
            "minuto": to_int(r["minuto"]),
            "resultado": r["resultado_tiro"],
            "situacion": sit,
            "equipo": r.get("equipo_tiro", ""),
            "jugador": r.get("jugador", ""),
            "es_zona_14": is_z14,
            "oso_on": is_on,
            "es_gol": is_goal,
            "es_bloqueado": is_blk,
            "dentro_area": in_box,
            "pareja": r.get("pareja_mediocampo", ""),
        })
        if sit not in sit_agg:
            sit_agg[sit] = {
                "situacion": sit,
                "label": SITUACION_LABELS.get(sit, sit),
                "on_tiros": 0,
                "off_tiros": 0,
                "on_xg": 0.0,
                "off_xg": 0.0,
                "on_goles": 0,
                "off_goles": 0,
            }
        sa = sit_agg[sit]
        if is_on:
            sa["on_tiros"] += 1
            sa["on_xg"] += xg_v
            if is_goal:
                sa["on_goles"] += 1
        else:
            sa["off_tiros"] += 1
            sa["off_xg"] += xg_v
            if is_goal:
                sa["off_goles"] += 1

    situaciones_on_off = []
    for sa in sit_agg.values():
        situaciones_on_off.append({
            "situacion": sa["situacion"],
            "label": sa["label"],
            "on_tiros": sa["on_tiros"],
            "off_tiros": sa["off_tiros"],
            "on_xg": rnd(sa["on_xg"], 2),
            "off_xg": rnd(sa["off_xg"], 2),
            "on_goles": sa["on_goles"],
            "off_goles": sa["off_goles"],
            "total": sa["on_tiros"] + sa["off_tiros"],
        })
    situaciones_on_off.sort(key=lambda x: x["total"], reverse=True)

    # Resumen Zona 14 (fix Global lookup + detalle ON/OFF)
    z14_alcance_target = "Global Liga MX (Ap24-Ap26)" if scope_key == "Global" else alcance_duplas
    z14_on = next((r for r in zona14_eda if not torneo_id and r["alcance"] == z14_alcance_target and "(ON)" in r["estado_cancha"]), None)
    z14_off = next((r for r in zona14_eda if not torneo_id and r["alcance"] == z14_alcance_target and "(OFF)" in r["estado_cancha"]), None)

    def extract_eda_state(row: dict[str, str]) -> dict[str, Any]:
        return {
            "minutos_reales": to_int(row["minutos_reales"]),
            "nineties": rnd(to_float(row["nineties"]), 1),
            "tiros_concedidos": to_int(row["tiros_concedidos"]),
            "tiros_conc_p90": rnd(to_float(row["tiros_conc_p90"]), 2),
            "xga_p90": rnd(to_float(row["xga_p90"]), 2),
            "xg_por_tiro": rnd(to_float(row["xg_por_tiro"]), 3),
            "tiros_z14_p90": rnd(to_float(row["tiros_z14_p90"]), 2),
            "xga_z14_p90": rnd(to_float(row["xga_z14_p90"]), 2),
            "tiros_area_p90": rnd(to_float(row["tiros_area_p90"]), 2),
            "pct_bloqueados": rnd(to_float(row["pct_bloqueados"]), 1),
        }

    def calc_state_from_rows(shots_sub: list[dict[str, Any]], mins: float) -> dict[str, Any]:
        n90 = mins / 90.0 if mins > 0 else 0.0
        cnt = len(shots_sub)
        xg_tot = sum(s["xg"] for s in shots_sub)
        z14_s = [s for s in shots_sub if s["es_zona_14"]]
        area_cnt = sum(1 for s in shots_sub if s["dentro_area"])
        blk_cnt = sum(1 for s in shots_sub if s["es_bloqueado"])
        return {
            "minutos_reales": int(round(mins)),
            "nineties": rnd(n90, 1),
            "tiros_concedidos": cnt,
            "tiros_conc_p90": rnd(safe_div(cnt, n90), 2),
            "xga_p90": rnd(safe_div(xg_tot, n90), 2),
            "xg_por_tiro": rnd(safe_div(xg_tot, cnt), 3),
            "tiros_z14_p90": rnd(safe_div(len(z14_s), n90), 2),
            "xga_z14_p90": rnd(safe_div(sum(s["xg"] for s in z14_s), n90), 2),
            "tiros_area_p90": rnd(safe_div(area_cnt, n90), 2),
            "pct_bloqueados": rnd(safe_div(blk_cnt * 100.0, cnt), 1),
        }

    if z14_on and z14_off:
        on_detail = extract_eda_state(z14_on)
        off_detail = extract_eda_state(z14_off)
    else:
        mins_on = sum(to_float(r.get("oso_minutos")) or 0.0 for r in partidos_rows)
        mins_off = max(0.0, pj * 90.0 - mins_on)
        on_detail = calc_state_from_rows([s for s in shots_out if s["oso_on"]], mins_on)
        off_detail = calc_state_from_rows([s for s in shots_out if not s["oso_on"]], mins_off)

    on_rate = on_detail["tiros_z14_p90"]
    off_rate = off_detail["tiros_z14_p90"]
    red_pct = safe_div((on_rate - off_rate) * 100.0, off_rate) if (on_rate is not None and off_rate) else None
    delta_xga_pct = safe_div(((on_detail["xga_p90"] or 0.0) - (off_detail["xga_p90"] or 0.0)) * 100.0, off_detail["xga_p90"] or 0.0) if (on_detail["xga_p90"] is not None and off_detail["xga_p90"]) else None
    delta_xg_shot_pct = safe_div(((on_detail["xg_por_tiro"] or 0.0) - (off_detail["xg_por_tiro"] or 0.0)) * 100.0, off_detail["xg_por_tiro"] or 0.0) if (on_detail["xg_por_tiro"] is not None and off_detail["xg_por_tiro"]) else None
    delta_tiros_pct = safe_div(((on_detail["tiros_conc_p90"] or 0.0) - (off_detail["tiros_conc_p90"] or 0.0)) * 100.0, off_detail["tiros_conc_p90"] or 0.0) if (on_detail["tiros_conc_p90"] is not None and off_detail["tiros_conc_p90"]) else None

    # Conteos On/Off y resumen sidebar
    tit_rows = [r for r in partidos_rows if r["oso_estatus"] == "Titular"]
    aus_rows = [r for r in partidos_rows if r["oso_estatus"] == "Ausente"]
    gov_rows = [r for r in partidos_rows if r["pareja_mediocampo"] == "Oso + Omar Govea"]
    oth_rows = [r for r in tit_rows if r["pareja_mediocampo"] != "Oso + Omar Govea"]
    romo_rows = [r for r in tit_rows if r["pareja_mediocampo"] == "Oso + Luis Romo"]

    ppp_gov = safe_div(sum(to_float(x["puntos"]) or 0.0 for x in gov_rows), len(gov_rows))
    ppp_oth = safe_div(sum(to_float(x["puntos"]) or 0.0 for x in oth_rows), len(oth_rows))
    ppp_romo = safe_div(sum(to_float(x["puntos"]) or 0.0 for x in romo_rows), len(romo_rows))
    ppp_sin = safe_div(sum(to_float(x["puntos"]) or 0.0 for x in aus_rows), len(aus_rows))

    oso_node = next((x for x in mapa_posicional if "Oso" in x["jugador"]), None)
    govea_node = next((x for x in mapa_posicional if x["jugador"] == "Omar Govea"), None)
    dist_og = None
    if oso_node and govea_node and oso_node["x"] is not None and govea_node["x"] is not None:
        dist_og = rnd(math.hypot(oso_node["x"] - govea_node["x"], oso_node["y"] - govea_node["y"]), 1)

    # Cronología colectiva de partidos
    partidos_colectivos = [
        {
            "match_id": r["match_id"],
            "fecha": r["fecha"],
            "torneo_id": r["torneo_id"],
            "jornada": r["jornada"],
            "rival": r["rival"],
            "rival_team_id": resolve_team_id(r["rival"]),
            "condicion_corta": "L" if r.get("condicion") == "Local" else "V",
            "formacion_chivas": r.get("formacion_chivas", ""),
            "goles_favor": to_int(r["goles_favor"]),
            "goles_contra": to_int(r["goles_contra"]),
            "resultado": r.get("resultado", ""),
            "puntos": to_int(r["puntos"]) or 0,
            "xg_favor": rnd(to_float(r["xg_favor"]), 2),
            "xga_contra": rnd(to_float(r["xga_contra"]), 2),
            "xg_diff": rnd(to_float(r["xg_diff"]), 2),
            "posesion_pct": rnd(to_float(r["posesion_pct"]), 1),
            "tiros_favor": to_int(r["tiros_favor"]),
            "tiros_contra": to_int(r["tiros_contra"]),
            "porteria_cero": to_int(r["porteria_cero"]) == 1,
            "oso_estatus": r.get("oso_estatus", ""),
            "oso_minutos": to_int(r["oso_minutos"]) or 0,
            "pareja_mediocampo": r.get("pareja_mediocampo", ""),
        }
        for r in sorted(partidos_rows, key=lambda x: x["fecha"])
    ]

    # Formaciones tácticas
    by_form: dict[str, list[dict[str, str]]] = defaultdict(list)
    for r in partidos_rows:
        fm = (r.get("formacion_chivas") or "N/D").strip()
        by_form[fm].append(r)
    formaciones_out = []
    for fm_name, fm_rows in by_form.items():
        fpj = len(fm_rows)
        formaciones_out.append({
            "formacion": fm_name,
            "pj": fpj,
            "ppp": rnd(safe_div(sum(to_float(x["puntos"]) or 0.0 for x in fm_rows), fpj), 2),
            "xg_diff": rnd(safe_div(sum(to_float(x["xg_diff"]) or 0.0 for x in fm_rows), fpj), 2),
            "porteria_cero_pct": rnd(safe_div(sum(to_int(x["porteria_cero"]) or 0 for x in fm_rows) * 100.0, fpj), 1),
        })
    formaciones_out.sort(key=lambda x: (x["pj"], x["ppp"] or 0.0), reverse=True)

    # Local (Akron) vs Visitante
    def calc_cond_split(cond_val: str) -> dict[str, Any]:
        sub = [r for r in partidos_rows if r.get("condicion") == cond_val]
        spj = len(sub)
        vv = sum(1 for x in sub if x.get("resultado") == "V")
        ee = sum(1 for x in sub if x.get("resultado") == "E")
        dd = sum(1 for x in sub if x.get("resultado") == "D")
        return {
            "pj": spj,
            "ppp": rnd(safe_div(sum(to_float(x["puntos"]) or 0.0 for x in sub), spj), 2),
            "xg": rnd(safe_div(sum(to_float(x["xg_favor"]) or 0.0 for x in sub), spj), 2),
            "xga": rnd(safe_div(sum(to_float(x["xga_contra"]) or 0.0 for x in sub), spj), 2),
            "cs_pct": rnd(safe_div(sum(to_int(x["porteria_cero"]) or 0 for x in sub) * 100.0, spj), 1),
            "record_ved": f"{vv}V-{ee}E-{dd}D",
        }

    local_visitante = {
        "local": calc_cond_split("Local"),
        "visitante": calc_cond_split("Visitante"),
    }

    # Métricas colectivas extra por partido
    def mean_col(col: str, digits: int = 2) -> float | None:
        vals = [to_float(r.get(col)) for r in partidos_rows if to_float(r.get(col)) is not None]
        return rnd(safe_div(sum(vals), len(vals)), digits) if vals else None

    perfil_colectivo_extra = {
        "goles_favor_p": mean_col("goles_favor", 2),
        "goles_contra_p": mean_col("goles_contra", 2),
        "big_chances_favor_p": mean_col("big_chances_favor", 2),
        "big_chances_contra_p": mean_col("big_chances_contra", 2),
        "tiros_favor_p": mean_col("tiros_favor", 1),
        "tiros_contra_p": mean_col("tiros_contra", 1),
        "tiros_contra_area_p": mean_col("tiros_contra_area", 1),
        "pases_cmp_pct_equipo": mean_col("pases_cmp_pct_equipo", 1),
    }

    # 6 zonas defensivas de peligro (para Mapa de Peligro por Zonas)
    zdefs = [
        ("area_chica", "Área Chica"),
        ("centro_area", "Centro del Área"),
        ("izq_area", "Área Izquierda"),
        ("der_area", "Área Derecha"),
        ("zona_14", "Zona 14 Central"),
        ("media_dist", "Media Dist. / Lat."),
    ]
    zstats: dict[str, dict[str, Any]] = {
        zid: {"id": zid, "label": zlbl, "tiros": 0, "tiros_on": 0, "tiros_off": 0, "xg": 0.0, "xg_on": 0.0, "xg_off": 0.0, "goles": 0}
        for zid, zlbl in zdefs
    }
    for s in shots_out:
        sx_v = s["x"] if s["x"] is not None else 75.0
        sy_v = s["y"] if s["y"] is not None else 34.0
        if sx_v >= 99.5 and 24.84 <= sy_v <= 43.16:
            zid = "area_chica"
        elif 88.5 <= sx_v < 99.5 and 22.0 <= sy_v <= 46.0:
            zid = "centro_area"
        elif sx_v >= 88.5 and sy_v < 22.0:
            zid = "izq_area"
        elif sx_v >= 88.5 and sy_v > 46.0:
            zid = "der_area"
        elif s["es_zona_14"]:
            zid = "zona_14"
        else:
            zid = "media_dist"
        zb = zstats[zid]
        zb["tiros"] += 1
        zb["xg"] += s["xg"]
        if s["es_gol"]:
            zb["goles"] += 1
        if s["oso_on"]:
            zb["tiros_on"] += 1
            zb["xg_on"] += s["xg"]
        else:
            zb["tiros_off"] += 1
            zb["xg_off"] += s["xg"]

    tot_shots_all = len(shots_out)
    zonas_tiro_resumen = [
        {
            "id": zb["id"],
            "label": zb["label"],
            "tiros": zb["tiros"],
            "tiros_on": zb["tiros_on"],
            "tiros_off": zb["tiros_off"],
            "xg": rnd(zb["xg"], 2),
            "xg_on": rnd(zb["xg_on"], 2),
            "xg_off": rnd(zb["xg_off"], 2),
            "goles": zb["goles"],
            "pct_tiros": rnd(safe_div(zb["tiros"] * 100.0, tot_shots_all) or 0.0, 1),
        }
        for zb in zstats.values()
    ]

    # Sinergia del Doble Pivote (Oso González + Omar Govea en partidos compartidos)
    gov_mids = {r["match_id"] for r in gov_rows}

    def duo_player_stats(is_oso_flag: bool) -> dict[str, Any] | None:
        if not gov_mids:
            return None
        sub = [
            r for r in mc_logs
            if r["match_id"] in gov_mids
            and ((to_float(r.get("minutos")) or 0.0) > 0)
            and (("Oso" in r["jugador"]) if is_oso_flag else (r["jugador"] == "Omar Govea"))
        ]
        if not sub:
            return None
        mins = sum(to_float(r.get("minutos")) or 0.0 for r in sub)
        n90 = mins / 90.0 if mins > 0 else 0.0

        def p90(col: str, digits: int = 2) -> float | None:
            return rnd(safe_div(sum(to_float(r.get(col)) or 0.0 for r in sub), n90), digits) if n90 else None

        def pct_two(c1: str, c2: str) -> float | None:
            den = sum(to_float(r.get(c2)) or 0.0 for r in sub)
            return rnd(safe_div(sum(to_float(r.get(c1)) or 0.0 for r in sub) * 100.0, den), 1) if den else None

        rats = [to_float(r.get("rating")) for r in sub if to_float(r.get("rating")) is not None]
        bloq_desp = sum((to_float(r.get("bloqueos")) or 0.0) + (to_float(r.get("despejes")) or 0.0) for r in sub)
        return {
            "pj": len(sub),
            "minutos": int(round(mins)),
            "rating": rnd(safe_div(sum(rats), len(rats)), 2) if rats else None,
            "toques_90": p90("toques", 1),
            "pases_cmp_90": p90("pases_cmp", 1),
            "pases_pct": pct_two("pases_cmp", "pases_att"),
            "pases_ult_tercio_90": p90("pases_ultimo_tercio", 1),
            "balones_largos_pct": pct_two("balones_largos_cmp", "balones_largos_att"),
            "ocasiones_90": p90("ocasiones_creadas", 2),
            "tkl_int_90": p90("tkl_plus_int", 2),
            "acc_def_90": p90("acciones_defensivas", 2),
            "recup_90": p90("recuperaciones", 2),
            "bloq_desp_90": rnd(safe_div(bloq_desp, n90), 2) if n90 else None,
            "duelos_terr_pct": pct_two("duelos_terrestres_ganados", "duelos_terrestres_totales"),
            "duelos_aer_pct": pct_two("duelos_aereos_ganados", "duelos_aereos_totales"),
            "faltas_com_90": p90("faltas_cometidas", 2),
        }

    def duo_spatial_split(is_oso_flag: bool) -> dict[str, Any] | None:
        if not gov_mids:
            return None
        pts = [
            (to_float(r.get("x")), to_float(r.get("y")))
            for r in heatmap_rows
            if r["match_id"] in gov_mids
            and (("Oso" in r["jugador"]) if is_oso_flag else (r["jugador"] == "Omar Govea"))
        ]
        pts_v = [(xv, yv) for xv, yv in pts if xv is not None and yv is not None]
        n_pts = len(pts_v)
        if not n_pts:
            return None
        return {
            "n": n_pts,
            "def_pct": rnd(sum(1 for xv, _ in pts_v if xv < 35.0) * 100.0 / n_pts, 1),
            "mid_pct": rnd(sum(1 for xv, _ in pts_v if 35.0 <= xv <= 70.0) * 100.0 / n_pts, 1),
            "att_pct": rnd(sum(1 for xv, _ in pts_v if xv > 70.0) * 100.0 / n_pts, 1),
            "izq_pct": rnd(sum(1 for _, yv in pts_v if yv < 22.67) * 100.0 / n_pts, 1),
            "cen_pct": rnd(sum(1 for _, yv in pts_v if 22.67 <= yv <= 45.33) * 100.0 / n_pts, 1),
            "der_pct": rnd(sum(1 for _, yv in pts_v if yv > 45.33) * 100.0 / n_pts, 1),
        }

    big6_names = {"CF América", "Monterrey", "Toluca", "Cruz Azul", "Tigres", "Pumas"}

    def calc_big6_grp(sub_rows: list[dict[str, str]]) -> dict[str, Any] | None:
        bpj = len(sub_rows)
        if not bpj:
            return None
        bv = sum(1 for x in sub_rows if x.get("resultado") == "V")
        be = sum(1 for x in sub_rows if x.get("resultado") == "E")
        bd = sum(1 for x in sub_rows if x.get("resultado") == "D")
        return {
            "pj": bpj,
            "ppp": rnd(safe_div(sum(to_float(x["puntos"]) or 0.0 for x in sub_rows), bpj), 2),
            "xg_diff": rnd(safe_div(sum(to_float(x["xg_diff"]) or 0.0 for x in sub_rows), bpj), 2),
            "cs_pct": rnd(safe_div(sum(to_int(x["porteria_cero"]) or 0 for x in sub_rows) * 100.0, bpj), 1),
            "record_ved": f"{bv}V-{be}E-{bd}D",
        }

    sinergia_oso_govea = {
        "pj_juntos": len(gov_mids),
        "oso": duo_player_stats(True),
        "govea": duo_player_stats(False),
        "espacial": {
            "oso": duo_spatial_split(True),
            "govea": duo_spatial_split(False),
        } if gov_mids else None,
        "vs_top6": {
            "con_duo": calc_big6_grp([r for r in partidos_rows if r["rival"] in big6_names and r["match_id"] in gov_mids]),
            "otros": calc_big6_grp([r for r in partidos_rows if r["rival"] in big6_names and r["match_id"] not in gov_mids]),
        },
    }

    return {
        "scope": scope_key,
        "label": label,
        "alcance_duplas": alcance_duplas,
        "kpis": {
            "pj": pj,
            "pj_porteria_cero": cs_count,
            "pj_oso_titular": len(tit_rows),
            "pj_oso_ausente": len(aus_rows),
            "ppp": rnd(ppp, 2),
            "ppp_oso_titular": rnd(safe_div(sum(to_float(x["puntos"]) or 0.0 for x in tit_rows), len(tit_rows)), 2),
            "ppp_oso_ausente": rnd(ppp_sin, 2),
            "ppp_oso_govea": rnd(ppp_gov, 2),
            "pj_oso_govea": len(gov_rows),
            "xg_partido": rnd(xg_p, 2),
            "xga_partido": rnd(xga_p, 2),
            "xg_diff_partido": rnd(xg_diff_p, 2),
            "posesion_pct": rnd(pos_p, 1),
            "pct_porterias_cero": rnd(cs_pct, 1),
        },
        "sidebar_resumen": {
            "record_ved": record_ved,
            "posesion_media": rnd(pos_p, 1),
            "xg_diff_partido": rnd(xg_diff_p, 2),
            "total_toques_mc": sum(x["toques"] for x in mapa_posicional),
            "distancia_oso_govea_m": dist_og,
            "oso_govea_pj": len(gov_rows),
            "oso_govea_ppp": rnd(ppp_gov, 2),
            "otros_socios_pj": len(oth_rows),
            "otros_socios_ppp": rnd(ppp_oth, 2),
            "oso_romo_pj": len(romo_rows),
            "oso_romo_ppp": rnd(ppp_romo, 2),
            "ventaja_govea_vs_otros": rnd(ppp_gov - ppp_oth, 2) if (ppp_gov is not None and ppp_oth is not None) else None,
            "sin_oso_pj": len(aus_rows),
            "sin_oso_ppp": rnd(ppp_sin, 2),
        },
        "formaciones": formaciones_out,
        "local_visitante": local_visitante,
        "perfil_colectivo_extra": perfil_colectivo_extra,
        "zonas_tiro_resumen": zonas_tiro_resumen,
        "sinergia_oso_govea": sinergia_oso_govea,
        "zona14_resumen": {
            "tiros_z14_p90_on": on_rate,
            "tiros_z14_p90_off": off_rate,
            "reduccion_pct": rnd(red_pct, 1),
            "delta_xga_p90_pct": rnd(delta_xga_pct, 1),
            "delta_xg_tiro_pct": rnd(delta_xg_shot_pct, 1),
            "delta_tiros_p90_pct": rnd(delta_tiros_pct, 1),
            "on": on_detail,
            "off": off_detail,
        },
        "parejas": parejas_list,
        "duplas_lmx": duplas_out,
        "mapa_posicional": mapa_posicional,
        "tiros_concedidos": shots_out,
        "situaciones_on_off": situaciones_on_off,
        "partidos_colectivos": partidos_colectivos,
        "logs_mc_count": len(mc_logs),
    }


def build_payload() -> dict[str, Any]:
    competencias = read_csv_rows("dim_competencias.csv")
    scout_card = read_csv_rows("dim_oso_scout_card.csv")[0]
    partidos = read_csv_rows("fact_chivas_partidos.csv")
    oso_logs = read_csv_rows("fact_oso_match_logs.csv")
    mc_logs = read_csv_rows("fact_chivas_mediocentros_logs.csv")
    heatmap_coords = read_csv_rows("fact_mediocentros_heatmap_coords.csv")
    tiros_esp = read_csv_rows("fact_chivas_tiros_espacial.csv")
    radar_mc = read_csv_rows("fact_radar_mediocentros.csv")
    agg_top = read_csv_rows("agg_ligamx_top_mediocentros.csv")
    fact_lmx = read_csv_rows("fact_ligamx_mediocentros.csv")
    diag_top50 = read_csv_rows("eda_oso_diagnostico_top50.csv")
    duplas_lmx = read_csv_rows("agg_ligamx_duplas_mediocentros.csv")
    zona14_eda = read_csv_rows("eda_blindaje_zona14_on_off.csv")
    shortlist_raw = read_csv_rows("agg_panel3_shortlist_11.csv")
    radar_p3_raw = read_csv_rows("fact_panel3_radar_11.csv")

    torneos_list = [
        {
            "torneo_id": r["torneo_id"],
            "torneo_nombre": r["torneo_nombre"],
            "temporada": r["temporada"],
            "era_default": r["era_default"],
            "orden": to_int(r["orden_cronologico"]),
            "pj_chivas": sum(1 for p in partidos if p["torneo_id"] == r["torneo_id"]),
        }
        for r in sorted(competencias, key=lambda x: to_int(x["orden_cronologico"]) or 0)
    ]

    # Panel 1: Eras + Torneos individuales
    panel1_slices: dict[str, Any] = {}
    for scope_key, label, era_filter, alc in [
        ("Era Milito", "Era Milito (Ap25–Ap26)", "Era Milito", "Era Milito (Ap25-Ap26)"),
        ("Pre-Milito", "Pre-Milito (Ap24–Cl25)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)"),
        ("Global", "Global Liga MX (Ap24–Ap26)", None, "Global (Ap24-Ap26)"),
    ]:
        logs_f = [r for r in oso_logs if era_filter is None or r["era_dt"] == era_filter]
        hm_f = [r for r in heatmap_coords if era_filter is None or r["era_dt"] == era_filter]
        part_f = [r for r in partidos if era_filter is None or r["era_dt"] == era_filter]
        panel1_slices[scope_key] = compute_panel1_slice(
            scope_key=scope_key,
            label=label,
            alcance_radar=alc,
            oso_logs=logs_f,
            heatmap_rows=hm_f,
            partidos_rows=part_f,
            agg_top=agg_top,
            fact_lmx=fact_lmx,
            radar_rows=radar_mc,
            diag_rows=diag_top50,
            torneo_id=None,
        )

    for tr in torneos_list:
        tid = tr["torneo_id"]
        era_def = tr["era_default"]
        alc = ALCANCE_MAP[era_def]
        panel1_slices[tid] = compute_panel1_slice(
            scope_key=tid,
            label=f"{tr['torneo_nombre']} ({era_def})",
            alcance_radar=alc,
            oso_logs=[r for r in oso_logs if r["torneo_id"] == tid],
            heatmap_rows=[r for r in heatmap_coords if r["torneo_id"] == tid],
            partidos_rows=[r for r in partidos if r["torneo_id"] == tid],
            agg_top=agg_top,
            fact_lmx=fact_lmx,
            radar_rows=radar_mc,
            diag_rows=diag_top50,
            torneo_id=tid,
        )

    # Deltas comparativos Era Milito vs Pre-Milito para KPIs Panel 1
    def calc_deltas(a_slice: dict[str, Any], b_slice: dict[str, Any], suffix: str) -> dict[str, Any]:
        ka, kb = a_slice["kpis"], b_slice["kpis"]
        ia, ib = a_slice["indice_ancla"], b_slice["indice_ancla"]
        out: dict[str, Any] = {"suffix": suffix}
        for key in (
            "pct_titularidad",
            "rating_fotmob",
            "tkl_int_90",
            "acciones_defensivas_90",
            "pases_completados_90",
            "pct_precision_pase",
            "pct_pase_largo",
        ):
            if ka.get(key) is not None and kb.get(key) is not None:
                digits = 1 if key in ("pct_titularidad", "pases_completados_90", "pct_precision_pase", "pct_pase_largo") else 2
                out[key] = round(ka[key] - kb[key], digits)
        if ia.get("valor") is not None and ib.get("valor") is not None:
            out["indice_ancla"] = round(ia["valor"] - ib["valor"], 1)
        return out

    panel1_slices["Era Milito"]["deltas_vs"] = calc_deltas(
        panel1_slices["Era Milito"], panel1_slices["Pre-Milito"], "vs Pre"
    )
    panel1_slices["Pre-Milito"]["deltas_vs"] = calc_deltas(
        panel1_slices["Pre-Milito"], panel1_slices["Era Milito"], "vs Milito"
    )

    # Toques exactos [x, y] por match_id del Oso para la vista detallada por partido
    match_touches_by_id: dict[str, list[list[float]]] = defaultdict(list)
    for r in heatmap_coords:
        if r["player_id"] == OSO_ID:
            xv = to_float(r.get("x"))
            yv = to_float(r.get("y"))
            if xv is not None and yv is not None:
                match_touches_by_id[r["match_id"]].append([round(xv, 1), round(yv, 1)])

    # Panel 2: Eras + Torneos individuales + Deltas Era Milito vs Pre-Milito
    panel2_slices: dict[str, Any] = {}
    for scope_key, label, era_filter, alc in [
        ("Era Milito", "Era Milito (Ap25–Ap26)", "Era Milito", "Era Milito (Ap25-Ap26)"),
        ("Pre-Milito", "Pre-Milito (Ap24–Cl25)", "Pre-Milito", "Pre-Milito (Ap24-Cl25)"),
        ("Global", "Global Liga MX (Ap24–Ap26)", None, "Global (Ap24-Ap26)"),
    ]:
        part_f = [r for r in partidos if era_filter is None or r["era_dt"] == era_filter]
        mc_f = [r for r in mc_logs if era_filter is None or r["era_dt"] == era_filter]
        hm_f = [r for r in heatmap_coords if era_filter is None or r["era_dt"] == era_filter]
        tir_f = [r for r in tiros_esp if era_filter is None or r["era_dt"] == era_filter]
        panel2_slices[scope_key] = compute_panel2_slice(
            scope_key=scope_key,
            label=label,
            alcance_duplas=alc,
            partidos_rows=part_f,
            mc_logs=mc_f,
            heatmap_rows=hm_f,
            tiros_rows=tir_f,
            duplas_rows=duplas_lmx,
            zona14_eda=zona14_eda,
            torneo_id=None,
        )

    for tr in torneos_list:
        tid = tr["torneo_id"]
        era_def = tr["era_default"]
        alc = ALCANCE_MAP[era_def]
        panel2_slices[tid] = compute_panel2_slice(
            scope_key=tid,
            label=f"{tr['torneo_nombre']} ({era_def})",
            alcance_duplas=alc,
            partidos_rows=[r for r in partidos if r["torneo_id"] == tid],
            mc_logs=[r for r in mc_logs if r["torneo_id"] == tid],
            heatmap_rows=[r for r in heatmap_coords if r["torneo_id"] == tid],
            tiros_rows=[r for r in tiros_esp if r["torneo_id"] == tid],
            duplas_rows=duplas_lmx,
            zona14_eda=zona14_eda,
            torneo_id=tid,
        )

    def calc_p2_deltas(a_slice: dict[str, Any], b_slice: dict[str, Any], suffix: str) -> dict[str, Any]:
        ka, kb = a_slice["kpis"], b_slice["kpis"]
        out: dict[str, Any] = {"suffix": suffix}
        for key in ("ppp", "xg_partido", "xga_partido", "pct_porterias_cero", "xg_diff_partido", "posesion_pct"):
            if ka.get(key) is not None and kb.get(key) is not None:
                digits = 1 if key in ("pct_porterias_cero", "posesion_pct") else 2
                out[key] = round(ka[key] - kb[key], digits)
        return out

    panel2_slices["Era Milito"]["deltas_vs"] = calc_p2_deltas(
        panel2_slices["Era Milito"], panel2_slices["Pre-Milito"], "vs Pre"
    )
    panel2_slices["Pre-Milito"]["deltas_vs"] = calc_p2_deltas(
        panel2_slices["Pre-Milito"], panel2_slices["Era Milito"], "vs Milito"
    )

    # Panel 3: Oso + Mediana Top 50 + 11 Relevos
    ejes_canon = [
        (1, "Entradas / 90"),
        (2, "Intercepciones / 90"),
        (3, "Acc. Defensivas / 90"),
        (4, "Recuperaciones / 90"),
        (5, "Pases Precisos / 90"),
        (6, "% Precisión Pase"),
        (7, "% Pase Largo"),
        (8, "Ocasiones Creadas / 90"),
    ]
    radar_by_pid: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for r in radar_p3_raw:
        radar_by_pid[r["player_id"]][r["eje_radar"]] = {
            "orden": to_int(r["orden_eje"]),
            "eje": r["eje_radar"],
            "valor_real": rnd(to_float(r["valor_real"]), 2),
            "percentil": rnd(to_float(r["percentil_0_100"]), 1),
        }

    def full_8_axes(pid: str) -> tuple[list[dict[str, Any]], int]:
        src = radar_by_pid.get(pid, {})
        axes: list[dict[str, Any]] = []
        omitted = 0
        for ord_idx, eje_name in ejes_canon:
            if eje_name in src:
                axes.append(src[eje_name])
            else:
                omitted += 1
                axes.append({
                    "orden": ord_idx,
                    "eje": eje_name,
                    "valor_real": None,
                    "percentil": None,
                })
        return axes, omitted

    oso_axes, _ = full_8_axes(OSO_ID)
    top50_axes, _ = full_8_axes("0")

    torneo_orden = {tr["torneo_id"]: (tr["orden"] or 99) for tr in torneos_list}
    torneo_corto_map = {
        "LMX_AP24": "Ap24",
        "LMX_CL25": "Cl25",
        "LMX_AP25": "Ap25",
        "LMX_CL26": "Cl26",
        "LMX_AP26": "Ap26",
    }

    agg_milito_by_pid: dict[str, dict[str, str]] = {
        r["player_id"]: r
        for r in agg_top
        if r["alcance"] == "Era Milito (Ap25-Ap26)"
    }
    fact_by_pid: dict[str, list[dict[str, str]]] = defaultdict(list)
    for fr in fact_lmx:
        fact_by_pid[fr["player_id"]].append(fr)

    def build_extended_profile(pid: str, axes: list[dict[str, Any]]) -> dict[str, Any]:
        ar = agg_milito_by_pid.get(pid)
        radar_map = {ax["eje"]: ax for ax in axes}

        def r_val(eje_name: str, digits: int = 2) -> float | None:
            ax = radar_map.get(eje_name)
            return rnd(ax["valor_real"], digits) if ax and ax.get("valor_real") is not None else None

        def r_pct(eje_name: str) -> float | None:
            ax = radar_map.get(eje_name)
            return rnd(ax["percentil"], 1) if ax and ax.get("percentil") is not None else None

        xg_v = rnd(to_float(ar["xg_per90"]), 3) if ar else None
        xa_v = rnd(to_float(ar["xa_per90"]), 3) if ar else None
        xg_xa_v = rnd((xg_v or 0.0) + (xa_v or 0.0), 3) if (xg_v is not None or xa_v is not None) else None

        return {
            "en_universo_ligamx": ar is not None,
            "pj": to_int(ar["partidos_jugados"]) if ar else None,
            "nineties": rnd(to_float(ar["nineties_totales"]), 1) if ar else None,
            "ranking_ancla": to_int(ar["ranking_ancla"]) if ar else None,
            "ranking_completo": to_int(ar["ranking_completo"]) if ar else None,
            "indice_mediocentro_completo": rnd(to_float(ar["indice_mediocentro_completo"]), 1) if ar else None,
            "score_progresion_ofensiva": rnd(to_float(ar["score_progresion_ofensiva"]), 1) if ar else None,
            "pases_precisos_90": rnd(to_float(ar["pases_precisos_per90"]), 1) if ar else r_val("Pases Precisos / 90", 1),
            "balones_largos_90": rnd(to_float(ar["balones_largos_per90"]), 2) if ar else None,
            "ocasiones_creadas_90": rnd(to_float(ar["ocasiones_creadas_per90"]), 2) if ar else r_val("Ocasiones Creadas / 90", 2),
            "xa_90": xa_v,
            "xg_90": xg_v,
            "xg_xa_90": xg_xa_v,
            "goles_90": rnd(to_float(ar["goles_per90"]), 3) if ar else None,
            "regates_exitosos_90": rnd(to_float(ar["regates_exitosos_per90"]), 2) if ar else None,
            "recuperaciones_90": rnd(to_float(ar["recuperaciones_per90"]), 2) if ar else r_val("Recuperaciones / 90", 2),
            "recup_ultimo_tercio_90": rnd(to_float(ar["recuperaciones_ultimo_tercio_per90"]), 2) if ar else None,
            "bloqueos_90": rnd(to_float(ar["bloqueos_per90"]), 2) if ar else None,
            "despejes_90": rnd(to_float(ar["despejes_per90"]), 2) if ar else None,
            "faltas_cometidas_90": rnd(to_float(ar["faltas_cometidas_per90"]), 2) if ar else None,
            "pct_rating": rnd(to_float(ar["rating_pct_rank"]), 1) if ar else None,
            "pct_xa_90": rnd(to_float(ar["xa_per90_pct_rank"]), 1) if ar else None,
            "pct_xg_90": rnd(to_float(ar["xg_per90_pct_rank"]), 1) if ar else None,
            "pct_regates_90": rnd(to_float(ar["regates_exitosos_per90_pct_rank"]), 1) if ar else None,
            "pct_recup_ultimo_tercio_90": rnd(to_float(ar["recuperaciones_ultimo_tercio_per90_pct_rank"]), 1) if ar else None,
            "pct_entradas_90": r_pct("Entradas / 90"),
            "pct_intercepciones_90": r_pct("Intercepciones / 90"),
            "pct_acc_def_90": r_pct("Acc. Defensivas / 90"),
            "pct_recuperaciones_90": r_pct("Recuperaciones / 90"),
            "pct_pases_precisos_90": r_pct("Pases Precisos / 90"),
            "pct_precision_pase": r_pct("% Precisión Pase"),
            "pct_pase_largo": r_pct("% Pase Largo"),
            "pct_ocasiones_creadas_90": r_pct("Ocasiones Creadas / 90"),
        }

    def build_evolucion_torneos(pid: str) -> list[dict[str, Any]]:
        rows = sorted(
            fact_by_pid.get(pid, []),
            key=lambda fr: torneo_orden.get(fr["torneo_id"], 99),
        )
        out_t: list[dict[str, Any]] = []
        for fr in rows:
            xg_t = to_float(fr.get("xg_per90"))
            xa_t = to_float(fr.get("xa_per90"))
            out_t.append({
                "torneo_id": fr["torneo_id"],
                "torneo_corto": torneo_corto_map.get(fr["torneo_id"], fr["torneo_id"]),
                "orden": torneo_orden.get(fr["torneo_id"], 99),
                "era_dt": fr.get("era_dt", ""),
                "equipo": fr.get("equipo", ""),
                "team_id": resolve_team_id(fr.get("equipo", "")),
                "pj": to_int(fr.get("partidos_jugados")),
                "minutos": to_int(fr.get("minutos")),
                "rating": rnd(to_float(fr.get("rating")), 2),
                "indice_ancla": rnd(to_float(fr.get("indice_ancla_global")), 1),
                "tkl_int_90": rnd(to_float(fr.get("tkl_plus_int_per90")), 2),
                "pases_precisos_90": rnd(to_float(fr.get("pases_precisos_per90")), 1),
                "xg_xa_90": rnd((xg_t or 0.0) + (xa_t or 0.0), 3) if (xg_t is not None or xa_t is not None) else None,
            })
        return out_t

    oso_row = next(r for r in shortlist_raw if to_int(r["es_oso"]) == 1)
    oso_base = {
        "player_id": oso_row["player_id"],
        "jugador": oso_row["jugador"],
        "club": oso_row["club"],
        "team_id": resolve_team_id(oso_row["club"]) or "7807",
        "edad": to_int(oso_row["edad"]),
        "edad_label": f"{to_int(oso_row['edad'])} años",
        "arquetipo": oso_row["arquetipo"],
        "minutos": to_int(oso_row["minutos"]),
        "indice_ancla": rnd(to_float(oso_row["indice_ancla"]), 1),
        "ranking_ancla_ref": oso_row["ranking_ancla_ref"],
        "score_trabajo_fisico": rnd(to_float(oso_row["score_trabajo_fisico"]), 1),
        "score_equilibrio_pase": rnd(to_float(oso_row["score_equilibrio_pase"]), 1),
        "tkl_plus_int_90": rnd(to_float(oso_row["tkl_plus_int_90"]), 2),
        "acc_def_90": rnd(to_float(oso_row["acc_def_90"]), 2),
        "pases_cmp_pct": rnd(to_float(oso_row["pases_cmp_pct"]), 1),
        "balones_largos_pct": rnd(to_float(oso_row["balones_largos_pct"]), 1),
        "rating": rnd(to_float(oso_row["rating"]), 2),
        "dictamen_scouting": oso_row["dictamen_scouting"],
        "foto_hero": "assets/players/oso_hero_panel1.jpg",
        "radar": oso_axes,
        "perfil_extendido": build_extended_profile(OSO_ID, oso_axes),
        "evolucion_torneos": build_evolucion_torneos(OSO_ID),
    }

    candidatos_list: list[dict[str, Any]] = []
    shortlist_pids: set[str] = {OSO_ID}
    for r in shortlist_raw:
        if to_int(r["es_oso"]) == 1:
            continue
        pid = r["player_id"]
        shortlist_pids.add(pid)
        axes, omitted = full_8_axes(pid)
        edad_num = to_int(r["edad"]) or 0
        club_name = r["club"]
        foto_png = r["foto_archivo"].replace(".jpg", ".png")
        deltas_ejes = []
        for idx, ax in enumerate(axes):
            oso_p = oso_axes[idx]["percentil"]
            cand_p = ax["percentil"]
            deltas_ejes.append({
                "eje": ax["eje"],
                "delta_percentil": rnd(cand_p - oso_p, 1) if (cand_p is not None and oso_p is not None) else None,
            })
        candidatos_list.append({
            "player_id": pid,
            "jugador": r["jugador"],
            "club": club_name,
            "team_id": resolve_team_id(club_name),
            "liga_origen": r["liga_origen"],
            "categoria_scouting": r["categoria_scouting"],
            "edad": edad_num,
            "edad_label": f"{edad_num} años",
            "es_sub23": to_int(r["es_sub23"]) == 1,
            "arquetipo": r["arquetipo"],
            "minutos": to_int(r["minutos"]),
            "indice_ancla": rnd(to_float(r["indice_ancla"]), 1),
            "ranking_ancla_ref": r["ranking_ancla_ref"],
            "score_trabajo_fisico": rnd(to_float(r["score_trabajo_fisico"]), 1),
            "score_equilibrio_pase": rnd(to_float(r["score_equilibrio_pase"]), 1),
            "similitud_oso_pct": rnd(to_float(r["similitud_oso_pct"]), 1),
            "tkl_plus_int_90": rnd(to_float(r["tkl_plus_int_90"]), 2),
            "acc_def_90": rnd(to_float(r["acc_def_90"]), 2),
            "pases_cmp_pct": rnd(to_float(r["pases_cmp_pct"]), 1),
            "balones_largos_pct": rnd(to_float(r["balones_largos_pct"]), 1),
            "rating": rnd(to_float(r["rating"]), 2),
            "delta_indice_ancla": rnd((to_float(r["indice_ancla"]) or 0.0) - (oso_base["indice_ancla"] or 0.0), 1),
            "delta_pase_largo_pct": rnd((to_float(r["balones_largos_pct"]) or 0.0) - (oso_base["balones_largos_pct"] or 0.0), 1),
            "dictamen_scouting": r["dictamen_scouting"],
            "foto_local": f"assets/players/{foto_png}",
            "foto_hero": f"assets/players/heroes/{pid}_hero.jpg",
            "omitted_axes": omitted,
            "comparable_axes": 8 - omitted,
            "radar": axes,
            "deltas_ejes": deltas_ejes,
            "perfil_extendido": build_extended_profile(pid, axes),
            "evolucion_torneos": build_evolucion_torneos(pid),
        })

    universo_ligamx_77: list[dict[str, Any]] = []
    for r in agg_top:
        if r["alcance"] != "Era Milito (Ap25-Ap26)":
            continue
        xg_u = to_float(r.get("xg_per90"))
        xa_u = to_float(r.get("xa_per90"))
        universo_ligamx_77.append({
            "player_id": r["player_id"],
            "jugador": r["jugador"],
            "club": r["ultimo_equipo"],
            "team_id": resolve_team_id(r["ultimo_equipo"]),
            "minutos": to_int(r["minutos_totales"]),
            "ranking_ancla": to_int(r["ranking_ancla"]),
            "indice_ancla": rnd(to_float(r["indice_ancla_global"]), 1),
            "score_trabajo_fisico": rnd(to_float(r["score_trabajo_fisico"]), 1),
            "score_equilibrio_pase": rnd(to_float(r["score_equilibrio_pase"]), 1),
            "score_progresion_ofensiva": rnd(to_float(r["score_progresion_ofensiva"]), 1),
            "pases_precisos_90": rnd(to_float(r["pases_precisos_per90"]), 1),
            "pases_cmp_pct": rnd(to_float(r["pases_cmp_pct"]), 1),
            "ocasiones_creadas_90": rnd(to_float(r["ocasiones_creadas_per90"]), 2),
            "xg_90": rnd(xg_u, 3),
            "xa_90": rnd(xa_u, 3),
            "xg_xa_90": rnd((xg_u or 0.0) + (xa_u or 0.0), 3) if (xg_u is not None or xa_u is not None) else None,
            "rating": rnd(to_float(r["rating"]), 2),
            "es_oso": to_int(r["es_oso_gonzalez"]) == 1,
            "en_shortlist": r["player_id"] in shortlist_pids,
        })
    universo_ligamx_77.sort(key=lambda x: x["ranking_ancla"] or 999)

    rutas_ordenadas = [
        "1. Mexicano Sub-23 (Liga MX)",
        "2. Cantera / Expansión Sub-23",
        "3. Mexicano Edad Pico (Liga MX)",
    ]

    return {
        "meta": {
            "proyecto": "El Ancla de Milito · CDG Inteligencia Deportiva",
            "corte_fecha": "2026-11-22",
            "total_partidos_ligamx": len(partidos),
            "pj_pre_milito": sum(1 for r in partidos if r["era_dt"] == "Pre-Milito"),
            "pj_era_milito": sum(1 for r in partidos if r["era_dt"] == "Era Milito"),
            "torneos": torneos_list,
            "oso_card": {
                "player_id": scout_card["player_id"],
                "nombre_corto": "FERNANDO \"OSO\" GONZÁLEZ",
                "nombre_completo": scout_card["nombre_completo"],
                "dorsal": scout_card["dorsal"],
                "equipo": scout_card["equipo"],
                "fecha_nacimiento": "27/01/1994",
                "edad": to_int(scout_card["edad"]),
                "estatura_cm": to_int(scout_card["estatura_cm"]),
                "nacionalidad": "México",
                "pie": "Derecho",
                "posicion": "Pivote Defensivo (DM)",
                "arquetipo": scout_card["arquetipo_tactico"],
                "valor_mercado": "€1.2M",
                "fin_contrato": scout_card["fin_contrato"],
            },
        },
        "panel1_oso": {
            "default_scope": "Era Milito",
            "slices": panel1_slices,
            "match_touches_by_id": dict(match_touches_by_id),
        },
        "panel2_colectivo": {
            "default_scope": "Era Milito",
            "slices": panel2_slices,
        },
        "panel3_relevos": {
            "rutas_mercado": rutas_ordenadas,
            "oso_base": oso_base,
            "mediana_top50": top50_axes,
            "candidatos": candidatos_list,
            "universo_ligamx_77": universo_ligamx_77,
        },
    }


def verify_payload(payload: dict[str, Any], json_str: str) -> list[str]:
    errors: list[str] = []
    if any(tok in json_str for tok in ("NaN", "Infinity", "undefined")):
        errors.append("Se encontraron tokens inválidos (NaN/Infinity/undefined) en el JSON.")

    m = payload["meta"]
    if m["total_partidos_ligamx"] != 92 or len(m["torneos"]) != 5:
        errors.append(f"Meta inválida: {m['total_partidos_ligamx']} PJ, {len(m['torneos'])} torneos.")

    # Paridad Panel 1 Era Milito
    p1 = payload["panel1_oso"]["slices"]["Era Milito"]
    k1 = p1["kpis"]
    expected_p1 = {
        "pj": 47,
        "pct_titularidad": 89.4,
        "titularidades": 42,
        "rating_fotmob": 7.03,
        "tkl_int_90": 3.70,
        "acciones_defensivas_90": 5.67,
        "pases_completados_90": 51.3,
        "pct_precision_pase": 87.3,
    }
    for k, exp in expected_p1.items():
        if abs((k1[k] or 0) - exp) > 0.02:
            errors.append(f"Panel 1 Era Milito {k}: obtenido {k1[k]} vs esperado {exp}")
    if p1["indice_ancla"]["valor"] != 66.4 or p1["indice_ancla"]["ranking"] != 14 or p1["indice_ancla"]["universo"] != 77:
        errors.append(f"Panel 1 Índice Ancla inesperado: {p1['indice_ancla']}")

    for p in payload["panel1_oso"]["slices"]["Global"]["match_logs"]:
        if not p["rival_team_id"]:
            errors.append(f"Rival sin team_id mapeado en match_logs: {p['rival']}")

    # Paridad Panel 2 Global y Era Milito
    p2g_slice = payload["panel2_colectivo"]["slices"]["Global"]
    p2g = p2g_slice["kpis"]
    if (p2g["ppp"], p2g["xg_partido"], p2g["xga_partido"], p2g["pct_porterias_cero"]) != (1.62, 1.54, 1.04, 35.9):
        errors.append(f"Panel 2 Global KPIs inesperados: {p2g}")
    if p2g_slice["zona14_resumen"]["reduccion_pct"] != -16.6:
        errors.append(f"Panel 2 Global Zona 14 inesperada: {p2g_slice['zona14_resumen']}")
    p2m_slice = payload["panel2_colectivo"]["slices"]["Era Milito"]
    p2m = p2m_slice["kpis"]
    if (p2m["ppp"], p2m["xg_partido"], p2m["xga_partido"], p2m["pct_porterias_cero"]) != (1.81, 1.71, 1.06, 36.8):
        errors.append(f"Panel 2 Era Milito KPIs inesperados: {p2m}")
    if p2m_slice["zona14_resumen"]["reduccion_pct"] != -10.3:
        errors.append(f"Panel 2 Era Milito Zona 14 inesperada: {p2m_slice['zona14_resumen']}")
    if len(p2m_slice["duplas_lmx"]) != 19:
        errors.append("Panel 2 Era Milito no tiene 19 duplas LMX.")

    # Paridad Panel 3
    cands = payload["panel3_relevos"]["candidatos"]
    if len(cands) != 11:
        errors.append(f"Panel 3 candidatos: {len(cands)} vs 11 esperados.")
    garza = next((c for c in cands if c["player_id"] == "1572849"), None)
    if not garza or garza["club"] != "Monterrey" or garza["edad_label"] != "21 años" or garza["indice_ancla"] != 79.6:
        errors.append(f"Panel 3 César Garza inválido: {garza}")
    padilla = next((c for c in cands if c["player_id"] == "9900001"), None)
    if not padilla or padilla["omitted_axes"] != 2 or padilla["comparable_axes"] != 6:
        errors.append(f"Panel 3 Germán Padilla inválido: {padilla}")
    univ = payload["panel3_relevos"].get("universo_ligamx_77", [])
    if len(univ) != 77:
        errors.append(f"Panel 3 universo_ligamx_77: {len(univ)} vs 77 esperados.")
    for c in cands:
        if not c["team_id"]:
            errors.append(f"Panel 3 candidato sin team_id: {c['jugador']} ({c['club']})")
        hero_rel = c.get("foto_hero", "")
        if not hero_rel or not (WEB_DIR / hero_rel).exists():
            errors.append(f"Panel 3 candidato sin foto_hero existente: {c['jugador']} ({hero_rel})")

    return errors


def main() -> None:
    STAGE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DATA_DIR.mkdir(parents=True, exist_ok=True)

    payload = build_payload()
    json_str = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    errors = verify_payload(payload, json_str)

    stage_json = STAGE_OUT_DIR / "dossier_oso_payload.json"
    web_json = WEB_DATA_DIR / "dossier_oso_payload.json"
    web_js = WEB_DATA_DIR / "dossier_oso_payload.js"

    stage_json.write_text(json_str, encoding="utf-8")
    web_json.write_text(json_str, encoding="utf-8")
    web_js.write_text(f"window.OSO_DOSSIER_PAYLOAD = {json_str};\n", encoding="utf-8")

    sha256 = hashlib.sha256(json_str.encode("utf-8")).hexdigest()[:16]
    size_kb = len(json_str.encode("utf-8")) / 1024.0

    p1_mil = payload["panel1_oso"]["slices"]["Era Milito"]
    p2_mil = payload["panel2_colectivo"]["slices"]["Era Milito"]
    p2_glob = payload["panel2_colectivo"]["slices"]["Global"]

    summary_md = f"""# Resumen del Contrato de Payload — Stage 01 (`01_payload`)

- **SHA-256 (prefijo 16):** `{sha256}`
- **Tamaño serializado:** `{size_kb:.1f} KB` (`dossier_oso_payload.json` y `.js`)
- **Muestra Liga MX:** `{payload['meta']['total_partidos_ligamx']}` PJ (`{payload['meta']['pj_pre_milito']}` Pre-Milito · `{payload['meta']['pj_era_milito']}` Era Milito · `{len(payload['meta']['torneos'])}` torneos)

## Paridad Verificada

- **Panel 1 (Era Milito):** `PJ={p1_mil['kpis']['pj']}`, `% Titularidad={p1_mil['kpis']['pct_titularidad']}%`, `Tit={p1_mil['kpis']['titularidades']}`, `Rating={p1_mil['kpis']['rating_fotmob']}`, `Tkl+Int/90={p1_mil['kpis']['tkl_int_90']}`, `Acc.Def/90={p1_mil['kpis']['acciones_defensivas_90']}`, `Pases/90={p1_mil['kpis']['pases_completados_90']}`, `% Pase={p1_mil['kpis']['pct_precision_pase']}%`, `Ancla={p1_mil['indice_ancla']['valor']} (#{p1_mil['indice_ancla']['ranking']} de {p1_mil['indice_ancla']['universo']})`, `Toques mapa={p1_mil['mapa_calor']['total_toques']}`
- **Panel 2 (Global):** `PPP={p2_glob['kpis']['ppp']}`, `xG={p2_glob['kpis']['xg_partido']}`, `xGA={p2_glob['kpis']['xga_partido']}`, `CS={p2_glob['kpis']['pct_porterias_cero']}%`
- **Panel 2 (Era Milito):** `PPP={p2_mil['kpis']['ppp']}`, `xG={p2_mil['kpis']['xg_partido']}`, `xGA={p2_mil['kpis']['xga_partido']}`, `CS={p2_mil['kpis']['pct_porterias_cero']}%`, `{len(p2_mil['duplas_lmx'])}` duplas LMX, `{len(p2_mil['tiros_concedidos'])}` disparos concedidos
- **Panel 3:** `{len(payload['panel3_relevos']['candidatos'])}` relevos (`César Garza = Monterrey, 21 años`, `Germán Padilla = 6 ejes comparables / 2 omitidos`)
"""
    (STAGE_OUT_DIR / "payload_contract_summary.md").write_text(summary_md, encoding="utf-8")

    if errors:
        check_text = "fail: " + "; ".join(errors) + "\n"
        (STAGE_OUT_DIR / "check.md").write_text(check_text, encoding="utf-8")
        print(check_text)
        raise SystemExit(1)

    check_text = (
        "pass — Payload JSON + JS generado con paridad 100% contra _Medidas_DAX.tmdl "
        f"({size_kb:.1f} KB, sha256:{sha256}).\n"
    )
    (STAGE_OUT_DIR / "check.md").write_text(check_text, encoding="utf-8")
    print(check_text.strip())


if __name__ == "__main__":
    main()
