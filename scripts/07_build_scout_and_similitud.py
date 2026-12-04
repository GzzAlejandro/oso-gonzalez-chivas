"""
Etapa 4 (Parte A): Construcción de la Tarjeta Scout de Fernando "Oso" González
(`dim_oso_scout_card.csv`), ranking de similitud posicional con filtro de
elegibilidad mexicana (`agg_scouting_similitud_oso.csv`) y auditoría interna
de jóvenes y canteranos de Chivas <= 25 años (`fact_scouting_jovenes_chivas.csv`).
"""

from __future__ import annotations

import base64
import json
import socket
import sqlite3
import time
from pathlib import Path
from typing import Any

import cloudscraper
import numpy as np
import pandas as pd
import urllib3.util.connection as urllib3_cn

# Forzar IPv4 para descargas estables
urllib3_cn.allowed_gai_family = lambda: socket.AF_INET

OSO_FOTMOB_ID = "430764"
CHIVAS_FOTMOB_ID = "7807"

BASE_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = BASE_DIR / "data" / "raw"
MATCHES_DIR = RAW_DIR / "matches"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
ASSETS_DIR = BASE_DIR / "docs" / "assets"
DB_PATH = BASE_DIR / "data" / "chivas_oso.db"
BIO_CACHE_PATH = RAW_DIR / "ligamx_players_bio_cache.json"

# Catálogo de jóvenes de Chivas (<= 25 años) en 1ra división, híbridos CB/DM y cantera
JOVENES_CHIVAS_OBJETIVO: dict[str, str] = {
    "1169763": "Reconvertible CB/DM (1er Equipo)",
    "1222037": "Pivote / Central DM-CB (1er Equipo)",
    "1170238": "Interior Ofensivo CM/AM (1er Equipo)",
    "927365": "Mediapunta AM/CM (1er Equipo)",
    "1786010": "Interior / Mediapunta Sub-20 (1er Equipo)",
    "1171126": "Interior / Extremo CM-AM (1er Equipo)",
    "1432376": "Defensor / Contención Sub-23",
    "1603102": "Central / Pivote Sub-21",
    "1125520": "Pivote Cantera Tapatío (DM)",
    "1801113": "Mediocentro Cantera Sub-20 (DM/CM)",
    "1603868": "Mediocentro Cantera Sub-20",
    "1625189": "Mediocentro Cantera Sub-20",
}


def descargar_imagen_base64(url: str, ruta_local: Path) -> str:
    """Descarga una imagen PNG si no está en caché y retorna su URI Base64."""
    ruta_local.parent.mkdir(parents=True, exist_ok=True)
    if not ruta_local.exists() or ruta_local.stat().st_size < 500:
        sesion = cloudscraper.create_scraper()
        resp = sesion.get(url, timeout=15)
        resp.raise_for_status()
        ruta_local.write_bytes(resp.content)
    b64 = base64.b64encode(ruta_local.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def cargar_o_descargar_bios(player_ids: list[str]) -> dict[str, dict[str, Any]]:
    """Obtiene nacionalidad, edad y posición principal de FotMob con caché en disco."""
    cache: dict[str, dict[str, Any]] = {}
    if BIO_CACHE_PATH.exists():
        cache = json.loads(BIO_CACHE_PATH.read_text(encoding="utf-8"))

    faltantes = [str(pid) for pid in player_ids if str(pid) not in cache]
    if faltantes:
        sesion = cloudscraper.create_scraper()
        for pid in faltantes:
            try:
                resp = sesion.get(f"https://www.fotmob.com/api/data/playerData?id={pid}", timeout=12)
                if resp.status_code == 200:
                    d = resp.json()
                    info = {i.get("title"): i.get("value", {}) for i in d.get("playerInformation", [])}
                    pos_p = d.get("positionDescription", {}).get("primaryPosition", {}).get("label", "")
                    cache[pid] = {
                        "name": d.get("name", ""),
                        "nacionalidad": str(info.get("Country", {}).get("fallback", "Unknown")),
                        "edad": info.get("Age", {}).get("numberValue"),
                        "estatura_cm": info.get("Height", {}).get("numberValue"),
                        "posicion_fotmob": pos_p,
                    }
                time.sleep(0.1)
            except Exception:
                pass
        BIO_CACHE_PATH.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    return cache


def construir_scout_card(
    conn: sqlite3.Connection, logo_b64: str, foto_b64: str, logo_url: str, foto_url: str
) -> pd.DataFrame:
    """Construye la tabla unitaria de perfil Scout del Oso a partir de datos reales."""
    oso_json = json.loads((RAW_DIR / f"oso_player_{OSO_FOTMOB_ID}.json").read_text(encoding="utf-8"))
    info_map = {item.get("title"): item.get("value", {}) for item in oso_json.get("playerInformation", [])}

    partidos_m = pd.read_sql_query(
        "SELECT * FROM fact_chivas_partidos WHERE era_dt = 'Era Milito'", conn
    )
    pj_milito = int((partidos_m["oso_minutos"] > 0).sum())
    tit_milito = int((partidos_m["oso_estatus"] == "Titular").sum())
    min_milito = int(partidos_m["oso_minutos"].sum())

    govea_rows = partidos_m[partidos_m["pareja_mediocampo"] == "Oso + Omar Govea"]
    ppp_govea = round(float(govea_rows["puntos"].mean()), 2) if not govea_rows.empty else np.nan

    agg = pd.read_sql_query(
        "SELECT * FROM agg_ligamx_top_mediocentros WHERE es_oso_gonzalez = 1", conn
    )
    row_m = agg[agg["alcance"] == "Era Milito (Ap25-Ap26)"].iloc[0]
    row_g = agg[agg["alcance"] == "Global (Ap24-Ap26)"].iloc[0]

    huella = pd.read_csv(PROCESSED_DIR / "eda_huella_espacial_mediocentros.csv")
    h_oso = huella[huella["jugador"] == 'Fernando "Oso" González'].iloc[0]

    z14 = pd.read_csv(PROCESSED_DIR / "eda_blindaje_zona14_on_off.csv")
    z_on = z14[(z14["alcance"].str.startswith("Global")) & (z14["estado_cancha"].str.contains("ON"))].iloc[0]
    z_off = z14[(z14["alcance"].str.startswith("Global")) & (z14["estado_cancha"].str.contains("OFF"))].iloc[0]
    red_z14 = round(100.0 * (float(z_on["tiros_z14_p90"]) - float(z_off["tiros_z14_p90"])) / float(z_off["tiros_z14_p90"]), 1)

    ficha = {
        "player_id": OSO_FOTMOB_ID,
        "jugador": 'Fernando "Oso" González',
        "nombre_completo": "Fernando Rubén González Pineda",
        "apodo": '"El Oso"',
        "dorsal": f"#{info_map.get('Shirt', {}).get('fallback', 28)}",
        "equipo": "Chivas",
        "logo_equipo_url": logo_url,
        "logo_equipo_base64": logo_b64,
        "foto_jugador_url": foto_url,
        "foto_jugador_base64": foto_b64,
        "fecha_nacimiento": oso_json.get("birthDate", {}).get("utcTime", "")[:10],
        "edad": int(info_map.get("Age", {}).get("numberValue", 32)),
        "estatura_cm": int(info_map.get("Height", {}).get("numberValue", 175)),
        "nacionalidad": str(info_map.get("Country", {}).get("fallback", "Mexico")),
        "posicion_principal": "Pivote Defensivo (DM - #5)",
        "arquetipo_tactico": str(row_m["arquetipo_tactico"]),
        "valor_mercado": str(info_map.get("Market value", {}).get("fallback", "€1.2m")),
        "fin_contrato": str(info_map.get("Contract end", {}).get("dateValue", "2028-06-30")),
        "partidos_era_milito": pj_milito,
        "titularidades_era_milito": tit_milito,
        "minutos_era_milito": min_milito,
        "indice_ancla_milito": float(row_m["indice_ancla_global"]),
        "ranking_ancla_milito": int(row_m["ranking_ancla"]),
        "indice_ancla_global": float(row_g["indice_ancla_global"]),
        "ranking_ancla_global": int(row_g["ranking_ancla"]),
        "ppp_con_govea": ppp_govea,
        "reduccion_tiros_z14_pct": f"{red_z14:+.1f}%",
        "radio_dispersion_m": float(h_oso["radio_dispersion_m"]),
        "centroide_x_m": float(h_oso["x_promedio_m"]),
        "centroide_y_m": float(h_oso["y_promedio_m"]),
        "fortalezas_clave": "Pases Precisos/90 (P89.6) · Entradas/90 (P86.4) · Intercepciones/90 (P85.7) · Acc. Def./90 (P77.9)",
        "debilidades_clave": "% Pase Largo (47.0%, P7.8) · Regates/90 (0.14, P12.3) · Faltas/90 (1.61, P24.7)",
    }
    return pd.DataFrame([ficha])


def construir_similitud_oso(conn: sqlite3.Connection, bios: dict[str, dict[str, Any]]) -> pd.DataFrame:
    """
    Calcula la similitud euclidiana frente al Oso en la Era Milito (N=77),
    añadiendo nacionalidad, edad, elegibilidad para Chivas (mexicanos) y
    ranking exclusivo entre futbolistas mexicanos y Sub-23.
    """
    df = pd.read_sql_query(
        "SELECT * FROM agg_ligamx_top_mediocentros WHERE alcance = 'Era Milito (Ap25-Ap26)'", conn
    )
    features = [
        "entradas_per90",
        "intercepciones_per90",
        "acciones_defensivas_per90",
        "recuperaciones_per90",
        "pases_cmp_pct",
        "pases_precisos_per90",
        "balones_largos_pct",
        "ocasiones_creadas_per90",
    ]
    mat = df[features].copy()
    for col in features:
        mat[col] = mat[col].fillna(mat[col].median())
        std = float(mat[col].std(ddof=0))
        mat[col] = (mat[col] - float(mat[col].mean())) / (std if std > 0 else 1.0)

    idx_oso = df.index[df["es_oso_gonzalez"] == 1][0]
    vec_oso = mat.loc[idx_oso].to_numpy(dtype=float)

    distancias = np.linalg.norm(mat.to_numpy(dtype=float) - vec_oso, axis=1)
    df["distancia_euclidiana"] = np.round(distancias, 3)
    df["similitud_con_oso_pct"] = np.round(100.0 * np.exp(-0.35 * distancias), 1)
    df["foto_jugador_url"] = df["player_id"].apply(
        lambda pid: f"https://images.fotmob.com/image_resources/playerimages/{pid}.png"
    )
    df["nacionalidad"] = df["player_id"].apply(lambda pid: bios.get(str(pid), {}).get("nacionalidad", "Unknown"))
    df["edad"] = df["player_id"].apply(lambda pid: bios.get(str(pid), {}).get("edad"))
    df["es_elegible_chivas"] = np.where(
        (df["nacionalidad"] == "Mexico") | (df["ultimo_equipo"] == "Chivas"), 1, 0
    )
    df["es_sub23"] = np.where(pd.to_numeric(df["edad"], errors="coerce") <= 23, 1, 0)

    def _cat(row: pd.Series) -> str:
        if row["ultimo_equipo"] == "Chivas":
            return "1. En Plantilla Chivas"
        if row["es_elegible_chivas"] == 1 and row["es_sub23"] == 1:
            return "2. Mexicano Sub-23 (Liga MX)"
        if row["es_elegible_chivas"] == 1:
            return "3. Mexicano Consolidado (Liga MX)"
        return "4. Extranjero (Referencia Liga MX)"

    df["categoria_scouting"] = df.apply(_cat, axis=1)

    cols_salida = [
        "player_id",
        "jugador",
        "ultimo_equipo",
        "nacionalidad",
        "edad",
        "es_elegible_chivas",
        "es_sub23",
        "categoria_scouting",
        "posicion_perfil",
        "arquetipo_tactico",
        "minutos_totales",
        "ranking_ancla",
        "indice_ancla_global",
        "score_trabajo_fisico",
        "score_equilibrio_pase",
        "entradas_per90",
        "intercepciones_per90",
        "tkl_plus_int_per90",
        "acciones_defensivas_per90",
        "pases_cmp_pct",
        "balones_largos_pct",
        "distancia_euclidiana",
        "similitud_con_oso_pct",
        "es_oso_gonzalez",
        "foto_jugador_url",
    ]
    out = df[cols_salida].sort_values(["distancia_euclidiana", "ranking_ancla"]).reset_index(drop=True)
    out["similitud_rank"] = out.index + 1

    # Ranking exclusivo entre jugadores mexicanos elegibles por Chivas
    out["similitud_rank_mexicanos"] = np.nan
    mask_mex = out["es_elegible_chivas"] == 1
    out.loc[mask_mex, "similitud_rank_mexicanos"] = range(1, int(mask_mex.sum()) + 1)
    return out


def construir_scouting_jovenes_chivas(
    bios: dict[str, dict[str, Any]], df_sim: pd.DataFrame
) -> pd.DataFrame:
    """
    Audita a todos los jóvenes y canteranos de Chivas (<= 25 años) con actividad
    o convocatorias en mediocampo / línea de contención a lo largo de los 103
    partidos cacheados de FotMob, contrastándolos contra el perfil del Oso.
    """
    sim_map = df_sim.set_index("player_id").to_dict("index")
    acum: dict[str, dict[str, Any]] = {
        pid: {
            "player_id": pid,
            "categoria_interna": cat,
            "convocatorias": 0,
            "partidos_jugados": 0,
            "titularidades": 0,
            "minutos": 0,
            "tkl": 0,
            "inter": 0,
            "acc_def": 0,
            "recup": 0,
            "pases_cmp": 0,
            "pases_att": 0,
            "largos_cmp": 0,
            "largos_att": 0,
            "ocasiones": 0,
            "faltas": 0,
            "ratings": [],
        }
        for pid, cat in JOVENES_CHIVAS_OBJETIVO.items()
    }

    for f in sorted(MATCHES_DIR.glob("match_*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        lu = d.get("content", {}).get("lineup", {})
        chv = lu.get("homeTeam", {}) if str(lu.get("homeTeam", {}).get("id")) == CHIVAS_FOTMOB_ID else lu.get("awayTeam", {})
        ps_all = d.get("content", {}).get("playerStats", {})

        for grp in ("starters", "subs"):
            for p in chv.get(grp, []):
                pid = str(p.get("id"))
                if pid not in acum:
                    continue
                rec = acum[pid]
                rec["convocatorias"] += 1
                if grp == "starters":
                    rec["titularidades"] += 1

                cats = ps_all.get(pid, {}).get("stats", [])
                if not cats:
                    continue
                mapa = {
                    k: v["stat"]
                    for cat in cats
                    for k, v in cat.get("stats", {}).items()
                    if isinstance(v, dict) and "stat" in v
                }
                mins = int((mapa.get("Minutes played") or {}).get("value") or 0)
                if mins <= 0:
                    continue

                rec["partidos_jugados"] += 1
                rec["minutos"] += mins
                rec["tkl"] += int((mapa.get("Tackles") or {}).get("value") or 0)
                rec["inter"] += int((mapa.get("Interceptions") or {}).get("value") or 0)
                rec["acc_def"] += int((mapa.get("Defensive actions") or {}).get("value") or 0)
                rec["recup"] += int((mapa.get("Recoveries") or {}).get("value") or 0)
                rec["pases_cmp"] += int((mapa.get("Accurate passes") or {}).get("value") or 0)
                rec["pases_att"] += int((mapa.get("Accurate passes") or {}).get("total") or 0)
                rec["largos_cmp"] += int((mapa.get("Accurate long balls") or {}).get("value") or 0)
                rec["largos_att"] += int((mapa.get("Accurate long balls") or {}).get("total") or 0)
                rec["ocasiones"] += int((mapa.get("Chances created") or {}).get("value") or 0)
                rec["faltas"] += int((mapa.get("Fouls committed") or {}).get("value") or 0)
                rat = (mapa.get("FotMob rating") or {}).get("value")
                if rat is not None:
                    rec["ratings"].append(float(rat))

    filas: list[dict[str, Any]] = []
    for pid, r in acum.items():
        bio = bios.get(pid, {})
        mins = r["minutos"]
        sim_row = sim_map.get(pid, {})

        tkl_int_p90 = round(90.0 * (r["tkl"] + r["inter"]) / mins, 2) if mins >= 180 else np.nan
        acc_def_p90 = round(90.0 * r["acc_def"] / mins, 2) if mins >= 180 else np.nan
        recup_p90 = round(90.0 * r["recup"] / mins, 2) if mins >= 180 else np.nan
        pases_pct = round(100.0 * r["pases_cmp"] / r["pases_att"], 1) if r["pases_att"] > 0 else np.nan
        largos_pct = round(100.0 * r["largos_cmp"] / r["largos_att"], 1) if r["largos_att"] > 0 else np.nan
        ocasiones_p90 = round(90.0 * r["ocasiones"] / mins, 2) if mins >= 180 else np.nan
        rating_prom = round(float(np.mean(r["ratings"])), 2) if r["ratings"] else np.nan

        if pid == "1222037":
            viabilidad = "Alta (Perfil Físico DM/CB en Plantel; 45.3% sim. en Puebla)"
        elif pid == "1169763":
            viabilidad = "Alta (Central/Pivote: 7.88 Acc.Def/90 y 91.1% pase; hoy usado de CB)"
        elif pid in ("1125520", "1801113", "1603102", "1432376"):
            viabilidad = "Incógnita Cantera (Pivote/Defensa sin minutos suficientes en 1ra)"
        elif pid in ("1170238", "927365", "1786010", "1171126"):
            viabilidad = "Baja como Ancla (Perfil Interior/Mediapunta ofensivo)"
        else:
            viabilidad = "Incógnita Cantera (Sin debut consolidado)"

        filas.append(
            {
                "player_id": pid,
                "jugador": bio.get("name", pid),
                "edad": bio.get("edad"),
                "nacionalidad": bio.get("nacionalidad", "Mexico"),
                "posicion_fotmob": bio.get("posicion_fotmob", ""),
                "categoria_interna": r["categoria_interna"],
                "convocatorias": r["convocatorias"],
                "partidos_jugados": r["partidos_jugados"],
                "titularidades": r["titularidades"],
                "minutos_chivas": mins,
                "tkl_plus_int_p90_chivas": tkl_int_p90,
                "acc_def_p90_chivas": acc_def_p90,
                "recup_p90_chivas": recup_p90,
                "pases_cmp_pct_chivas": pases_pct,
                "largos_pct_chivas": largos_pct,
                "ocasiones_p90_chivas": ocasiones_p90,
                "rating_prom_chivas": rating_prom,
                "similitud_oso_ligamx_pct": sim_row.get("similitud_con_oso_pct", np.nan),
                "viabilidad_relevo_oso": viabilidad,
            }
        )

    return pd.DataFrame(filas).sort_values(["minutos_chivas", "convocatorias"], ascending=False).reset_index(drop=True)


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    foto_url = f"https://images.fotmob.com/image_resources/playerimages/{OSO_FOTMOB_ID}.png"
    logo_url = f"https://images.fotmob.com/image_resources/logo/teamlogo/{CHIVAS_FOTMOB_ID}.png"

    foto_b64 = descargar_imagen_base64(foto_url, ASSETS_DIR / f"oso_{OSO_FOTMOB_ID}.png")
    logo_b64 = descargar_imagen_base64(logo_url, ASSETS_DIR / f"chivas_{CHIVAS_FOTMOB_ID}.png")

    with sqlite3.connect(DB_PATH) as conn:
        ids_ligamx = pd.read_sql_query(
            "SELECT DISTINCT player_id FROM agg_ligamx_top_mediocentros WHERE alcance = 'Era Milito (Ap25-Ap26)'",
            conn,
        )["player_id"].astype(str).tolist()
        todos_ids = sorted(set(ids_ligamx) | set(JOVENES_CHIVAS_OBJETIVO.keys()))
        bios = cargar_o_descargar_bios(todos_ids)

        df_scout = construir_scout_card(conn, logo_b64, foto_b64, logo_url, foto_url)
        df_sim = construir_similitud_oso(conn, bios)
        df_jovenes = construir_scouting_jovenes_chivas(bios, df_sim)

        df_scout.to_sql("dim_oso_scout_card", conn, index=False, if_exists="replace")
        df_sim.to_sql("agg_scouting_similitud_oso", conn, index=False, if_exists="replace")
        df_jovenes.to_sql("fact_scouting_jovenes_chivas", conn, index=False, if_exists="replace")

    df_scout.to_csv(PROCESSED_DIR / "dim_oso_scout_card.csv", index=False, encoding="utf-8-sig")
    df_sim.to_csv(PROCESSED_DIR / "agg_scouting_similitud_oso.csv", index=False, encoding="utf-8-sig")
    df_jovenes.to_csv(PROCESSED_DIR / "fact_scouting_jovenes_chivas.csv", index=False, encoding="utf-8-sig")

    print("=== 1. JÓVENES Y CANTERANOS DE CHIVAS (<= 25 AÑOS) VS PERFIL ANCLA ===")
    cols_j = ["jugador", "edad", "posicion_fotmob", "convocatorias", "partidos_jugados", "minutos_chivas", "tkl_plus_int_p90_chivas", "acc_def_p90_chivas", "pases_cmp_pct_chivas", "similitud_oso_ligamx_pct", "viabilidad_relevo_oso"]
    print(df_jovenes[cols_j].to_string(index=False))

    print("\n=== 2. TOP 15 MEDIOCENTROS 100% MEXICANOS ELEGIBLES EN LIGA MX (ERA MILITO) ===")
    mex = df_sim[df_sim["es_elegible_chivas"] == 1].head(15)
    cols_m = ["similitud_rank_mexicanos", "jugador", "ultimo_equipo", "edad", "categoria_scouting", "minutos_totales", "ranking_ancla", "indice_ancla_global", "tkl_plus_int_per90", "pases_cmp_pct", "similitud_con_oso_pct", "arquetipo_tactico"]
    print(mex[cols_m].to_string(index=False))


if __name__ == "__main__":
    main()
