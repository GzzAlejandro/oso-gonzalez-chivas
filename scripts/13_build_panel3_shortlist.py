"""
Construye los datasets unificados del Panel 3 (`03 · Scouting & Relevos Head-to-Head`):
  - `agg_panel3_shortlist_11.csv` (12 filas: Oso González + 11 candidatos elegibles)
  - `fact_panel3_radar_11.csv` (102 filas: Oso + Mediana Top 50 + 10 candidatos de 8 ejes + Germán Padilla con 6 ejes publicados)

Combina las métricas verificadas de Liga MX (Era Milito Ap25–Ap26, N=77 en `agg_ligamx_top_mediocentros.csv`
y `agg_scouting_similitud_oso.csv`) con los 3 perfiles Sub-23 de Cantera Chivas / Liga de Expansión MX
recopilados en Apertura 2026 (`Samir Inda`, `Saúl Zamora`, `Germán Padilla`).

Solo utiliza librería estándar de Python.
"""

from __future__ import annotations

import csv
import math
import shutil
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_DIR = BASE_DIR / "data" / "processed"
PBI_DIR = BASE_DIR / "powerbi" / "csv_para_powerbi"

LIGAMX_CSV = PROCESSED_DIR / "agg_ligamx_top_mediocentros.csv"
SIMILITUD_CSV = PROCESSED_DIR / "agg_scouting_similitud_oso.csv"
RADAR_CSV = PROCESSED_DIR / "fact_radar_mediocentros.csv"

OUT_SHORTLIST = PROCESSED_DIR / "agg_panel3_shortlist_11.csv"
OUT_RADAR = PROCESSED_DIR / "fact_panel3_radar_11.csv"

ALCANCE_MILITO = "Era Milito (Ap25-Ap26)"
OSO_ID = "430764"

EJES_ORDEN: list[tuple[int, str, str]] = [
    (1, "Entradas / 90", "entradas_per90"),
    (2, "Intercepciones / 90", "intercepciones_per90"),
    (3, "Acc. Defensivas / 90", "acciones_defensivas_per90"),
    (4, "Recuperaciones / 90", "recuperaciones_per90"),
    (5, "Pases Precisos / 90", "pases_precisos_per90"),
    (6, "% Precisión Pase", "pases_cmp_pct"),
    (7, "% Pase Largo", "balones_largos_pct"),
    (8, "Ocasiones Creadas / 90", "ocasiones_creadas_per90"),
]

CANDIDATOS_LIGAMX_META: list[dict[str, Any]] = [
    {
        "player_id": "1572849",
        "club_override": "Monterrey",
        "foto_archivo": "1572849_cesar_garza.jpg",
        "categoria_panel3": "1. Mexicano Sub-23 (Liga MX)",
        "dictamen": "Techo defensivo #1 Sub-21 de México (#2 Índice Ancla LMX · 4.76 Tkl+Int/90)",
    },
    {
        "player_id": "1110661",
        "foto_archivo": "1110661_fidel_ambriz.jpg",
        "categoria_panel3": "1. Mexicano Sub-23 (Liga MX)",
        "dictamen": "Clon Sub-23 más probado (55.1% similitud · 2,535' y 89.2% pase en Rayados)",
    },
    {
        "player_id": "1239856",
        "foto_archivo": "1239856_salvador_mariscal.jpg",
        "categoria_panel3": "1. Mexicano Sub-23 (Liga MX)",
        "dictamen": "Ancla puro calcado al perfil Oso (3.97 Tkl+Int/90 · 57.6% pase largo)",
    },
    {
        "player_id": "1520968",
        "foto_archivo": "1520968_victor_rios.jpg",
        "categoria_panel3": "1. Mexicano Sub-23 (Liga MX)",
        "dictamen": "Recuperador físico rodado en 1ra (3.75 Tkl+Int/90 · 2,030' con Atlas)",
    },
    {
        "player_id": "950681",
        "foto_archivo": "950681_marcel_ruiz.jpg",
        "categoria_panel3": "3. Mexicano Edad Pico (Liga MX)",
        "dictamen": "Salto de calidad élite en plenitud (70.2 Índice Ancla · 67.8% pase largo)",
    },
    {
        "player_id": "971628",
        "foto_archivo": "971628_erik_lira.jpg",
        "categoria_panel3": "3. Mexicano Edad Pico (Liga MX)",
        "dictamen": "Organizador consolidado con 4,084' y 89.2% pase; menor volumen de choque",
    },
    {
        "player_id": "1125498",
        "foto_archivo": "1125498_jeremy_marquez.jpg",
        "categoria_panel3": "3. Mexicano Edad Pico (Liga MX)",
        "dictamen": "Alta similitud táctica en presión intermedia (48.8% sim. · 3,350' en Cruz Azul)",
    },
    {
        "player_id": "1222037",
        "foto_archivo": "1222037_luis_gabriel_rey.jpg",
        "categoria_panel3": "3. Mexicano Edad Pico (Liga MX)",
        "dictamen": "Opción interna DM/CB ya conocida en casa (45.3% sim. · perfil físico)",
    },
]

# Métricas verificadas Ap26 (FotMob / Transfermarkt / Sofascore) — corte 2026-12-04
CANDIDATOS_EXPANSION_CANTERA: list[dict[str, Any]] = [
    {
        "player_id": "1801113",
        "jugador": "Samir Inda",
        "club": "CD Tapatío / Chivas",
        "liga_origen": "CD Tapatío · Expansión MX",
        "categoria_scouting": "2. Cantera / Expansión Sub-23",
        "edad": 19,
        "es_sub23": 1,
        "arquetipo": "Pivote Zurdo (Cantera)",
        "minutos": 360,
        "rating": 7.12,
        "entradas_per90": 1.75,
        "intercepciones_per90": 1.00,
        "acciones_defensivas_per90": 3.50,
        "recuperaciones_per90": 8.00,
        "pases_precisos_per90": 49.50,
        "pases_cmp_pct": 88.0,
        "balones_largos_pct": 45.0,
        "ocasiones_creadas_per90": 1.00,
        "foto_archivo": "1801113_samir_inda.jpg",
        "foto_url_fallback": "https://images.fotmob.com/image_resources/playerimages/1801113.png",
        "dictamen": "Joya zurda de casa (19a · 7.12 FotMob · 8.00 recup/90 · 88.0% pase · 6 bancas 1ra)",
    },
    {
        "player_id": "1125520",
        "jugador": "Saúl Zamora",
        "club": "CD Tapatío",
        "liga_origen": "CD Tapatío · Expansión MX",
        "categoria_scouting": "2. Cantera / Expansión Sub-23",
        "edad": 23,
        "es_sub23": 1,
        "arquetipo": "Organizador Zurdo (Cantera)",
        "minutos": 1008,
        "rating": 6.71,
        "entradas_per90": 1.25,
        "intercepciones_per90": 0.89,
        "acciones_defensivas_per90": 4.64,
        "recuperaciones_per90": 4.46,
        "pases_precisos_per90": 40.63,
        "pases_cmp_pct": 88.0,
        "balones_largos_pct": 64.9,
        "ocasiones_creadas_per90": 1.25,
        "foto_archivo": "1125520_saul_zamora.jpg",
        "foto_url_fallback": "https://images.fotmob.com/image_resources/playerimages/1125520.png",
        "dictamen": "Ancla más rodado del Tapatío (1,008' Ap26 · 88.0% pase · 64.9% pase largo)",
    },
    {
        "player_id": "9900001",
        "jugador": "Germán Padilla",
        "club": "Dorados de Sinaloa",
        "liga_origen": "Expansión MX",
        "categoria_scouting": "2. Cantera / Expansión Sub-23",
        "edad": 19,
        "es_sub23": 1,
        "arquetipo": "Ancla Puro (Expansión MX)",
        "minutos": 879,
        "rating": 6.89,
        "entradas_per90": 1.95,
        "intercepciones_per90": 2.20,
        "acciones_defensivas_per90": 7.20,
        "recuperaciones_per90": None,
        "pases_precisos_per90": 33.50,
        "pases_cmp_pct": 83.0,
        "balones_largos_pct": 60.9,
        "ocasiones_creadas_per90": None,
        "foto_archivo": "9900001_german_padilla.jpg",
        "foto_url_fallback": "",
        "dictamen": "Ancla #1 Sub-20 de Expansión (4.15 Tkl+Int/90 · 7.20 Acc.Def/90 · 60.9% largo)",
    },
]

SHORTLIST_FIELDS = [
    "player_id",
    "jugador",
    "es_oso",
    "club",
    "liga_origen",
    "categoria_scouting",
    "edad",
    "es_sub23",
    "arquetipo",
    "minutos",
    "indice_ancla",
    "ranking_ancla_ref",
    "score_trabajo_fisico",
    "score_equilibrio_pase",
    "similitud_oso_pct",
    "tkl_plus_int_90",
    "acc_def_90",
    "pases_cmp_pct",
    "balones_largos_pct",
    "rating",
    "dictamen_scouting",
    "foto_archivo",
    "foto_url_fallback",
]

RADAR_FIELDS = [
    "jugador_eje_id",
    "player_id",
    "jugador",
    "orden_eje",
    "eje_radar",
    "valor_real",
    "percentil_0_100",
]


def percentil_empirico(valor: float, distribucion: list[float]) -> float:
    """Percentil empírico (0–100) de `valor` contra la distribución de 77 mediocentros de Liga MX."""
    n = len(distribucion)
    if n == 0:
        return 50.0
    menores_o_iguales = sum(1 for v in distribucion if v <= valor)
    return round(100.0 * menores_o_iguales / n, 1)


def main() -> None:
    with LIGAMX_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        top77 = [r for r in csv.DictReader(f) if r["alcance"] == ALCANCE_MILITO]

    with SIMILITUD_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        sim_by_id = {r["player_id"]: r for r in csv.DictReader(f)}

    with RADAR_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        radar_milito = [r for r in csv.DictReader(f) if r["alcance"] == ALCANCE_MILITO]

    # Estadísticas base de los 77 mediocentros de Liga MX (para percentiles y similitud homogénea)
    distribuciones: dict[str, list[float]] = {}
    medias: dict[str, float] = {}
    stds: dict[str, float] = {}
    for _, _, col in EJES_ORDEN:
        vals = [float(r[col]) for r in top77 if r.get(col, "") != ""]
        distribuciones[col] = sorted(vals)
        mean_v = sum(vals) / len(vals)
        var_v = sum((v - mean_v) ** 2 for v in vals) / len(vals)
        medias[col] = mean_v
        stds[col] = math.sqrt(var_v) if var_v > 0 else 1.0

    oso_top = next(r for r in top77 if r["es_oso_gonzalez"] == "1")
    vec_oso_z = {col: (float(oso_top[col]) - medias[col]) / stds[col] for _, _, col in EJES_ORDEN}

    shortlist_rows: list[dict[str, Any]] = []
    radar_rows: list[dict[str, Any]] = []

    # 1. Fila de referencia: Mediana Top 50 Liga MX en fact_panel3_radar_11
    for r in radar_milito:
        if r["player_id"] == "0":
            radar_rows.append(
                {
                    "jugador_eje_id": f"0_{r['orden_eje']}",
                    "player_id": "0",
                    "jugador": r["jugador"],
                    "orden_eje": int(r["orden_eje"]),
                    "eje_radar": r["eje_radar"],
                    "valor_real": round(float(r["valor_real"]), 2),
                    "percentil_0_100": round(float(r["percentil_0_100"]), 1),
                }
            )

    # 2. Oso González + 8 candidatos de Liga MX
    ligamx_ids = [
        {
            "player_id": OSO_ID,
            "foto_archivo": "",
            "categoria_panel3": "0. Referencia Base (Chivas)",
            "dictamen": "Ancla titular de Milito en Chivas (#14 LMX · -16.6% tiros Z14 ON vs OFF)",
        },
        *CANDIDATOS_LIGAMX_META,
    ]
    radar_by_pid: dict[str, list[dict[str, str]]] = {}
    for r in radar_milito:
        radar_by_pid.setdefault(r["player_id"], []).append(r)

    top77_by_pid = {r["player_id"]: r for r in top77}

    for meta in ligamx_ids:
        pid = meta["player_id"]
        s = sim_by_id[pid]
        t = top77_by_pid[pid]
        es_oso = 1 if pid == OSO_ID else 0
        shortlist_rows.append(
            {
                "player_id": pid,
                "jugador": s["jugador"],
                "es_oso": es_oso,
                "club": meta.get("club_override") or s["ultimo_equipo"],
                "liga_origen": "Liga MX",
                "categoria_scouting": meta["categoria_panel3"],
                "edad": int(float(s["edad"])),
                "es_sub23": int(float(s["es_sub23"])),
                "arquetipo": s["arquetipo_tactico"],
                "minutos": int(float(s["minutos_totales"])),
                "indice_ancla": round(float(s["indice_ancla_global"]), 1),
                "ranking_ancla_ref": f"#{int(float(s['ranking_ancla']))} LMX",
                "score_trabajo_fisico": round(float(s["score_trabajo_fisico"]), 1),
                "score_equilibrio_pase": round(float(s["score_equilibrio_pase"]), 1),
                "similitud_oso_pct": round(float(s["similitud_con_oso_pct"]), 1),
                "tkl_plus_int_90": round(float(s["tkl_plus_int_per90"]), 2),
                "acc_def_90": round(float(s["acciones_defensivas_per90"]), 2),
                "pases_cmp_pct": round(float(s["pases_cmp_pct"]), 1),
                "balones_largos_pct": round(float(s["balones_largos_pct"]), 1),
                "rating": round(float(t["rating"]), 2) if t.get("rating") not in (None, "") else None,
                "dictamen_scouting": meta["dictamen"],
                "foto_archivo": meta["foto_archivo"],
                "foto_url_fallback": s["foto_jugador_url"] if es_oso == 0 else "",
            }
        )
        for rr in sorted(radar_by_pid[pid], key=lambda x: int(x["orden_eje"])):
            radar_rows.append(
                {
                    "jugador_eje_id": f"{pid}_{rr['orden_eje']}",
                    "player_id": pid,
                    "jugador": rr["jugador"],
                    "orden_eje": int(rr["orden_eje"]),
                    "eje_radar": rr["eje_radar"],
                    "valor_real": round(float(rr["valor_real"]), 2),
                    "percentil_0_100": round(float(rr["percentil_0_100"]), 1),
                }
            )

    # 3. 3 perfiles nuevos de Cantera Chivas / Liga de Expansión MX (benchmark vs N=77 Liga MX)
    for cand in CANDIDATOS_EXPANSION_CANTERA:
        pid = cand["player_id"]
        pcts: dict[str, float] = {}
        sq_diffs: list[float] = []

        for orden, eje_nom, col in EJES_ORDEN:
            val = cand.get(col)
            if val is None:
                continue
            pct = percentil_empirico(float(val), distribuciones[col])
            pcts[col] = pct
            z_c = (float(val) - medias[col]) / stds[col]
            sq_diffs.append((z_c - vec_oso_z[col]) ** 2)
            radar_rows.append(
                {
                    "jugador_eje_id": f"{pid}_{orden}",
                    "player_id": pid,
                    "jugador": cand["jugador"],
                    "orden_eje": orden,
                    "eje_radar": eje_nom,
                    "valor_real": round(float(val), 2),
                    "percentil_0_100": pct,
                }
            )

        def_cols = [c for c in ("entradas_per90", "intercepciones_per90", "acciones_defensivas_per90", "recuperaciones_per90") if c in pcts]
        pas_cols = [c for c in ("pases_precisos_per90", "pases_cmp_pct", "balones_largos_pct") if c in pcts]
        score_fis = round(sum(pcts[c] for c in def_cols) / len(def_cols), 1)
        score_pas = round(sum(pcts[c] for c in pas_cols) / len(pas_cols), 1)
        indice_ancla = round(0.5 * score_fis + 0.5 * score_pas, 1)

        # Escalar distancia euclidiana si faltan ejes (como Padilla 6/8) al espacio equivalente 8D
        k = len(sq_diffs)
        dist_8d = math.sqrt(sum(sq_diffs) * (8.0 / k))
        sim_pct = round(100.0 * math.exp(-0.35 * dist_8d), 1)
        tkl_int = round(float(cand["entradas_per90"]) + float(cand["intercepciones_per90"]), 2)

        shortlist_rows.append(
            {
                "player_id": pid,
                "jugador": cand["jugador"],
                "es_oso": 0,
                "club": cand["club"],
                "liga_origen": cand["liga_origen"],
                "categoria_scouting": cand["categoria_scouting"],
                "edad": cand["edad"],
                "es_sub23": cand["es_sub23"],
                "arquetipo": cand["arquetipo"],
                "minutos": cand["minutos"],
                "indice_ancla": indice_ancla,
                "ranking_ancla_ref": "Ref. ExpMX (vs 77 LMX)",
                "score_trabajo_fisico": score_fis,
                "score_equilibrio_pase": score_pas,
                "similitud_oso_pct": sim_pct,
                "tkl_plus_int_90": tkl_int,
                "acc_def_90": round(float(cand["acciones_defensivas_per90"]), 2),
                "pases_cmp_pct": round(float(cand["pases_cmp_pct"]), 1),
                "balones_largos_pct": round(float(cand["balones_largos_pct"]), 1),
                "rating": round(float(cand["rating"]), 2),
                "dictamen_scouting": cand["dictamen"],
                "foto_archivo": cand["foto_archivo"],
                "foto_url_fallback": cand["foto_url_fallback"],
            }
        )

    shortlist_rows.sort(key=lambda r: (-r["es_oso"], -r["similitud_oso_pct"], -r["indice_ancla"]))

    for path_out, fields, rows in (
        (OUT_SHORTLIST, SHORTLIST_FIELDS, shortlist_rows),
        (OUT_RADAR, RADAR_FIELDS, radar_rows),
    ):
        path_out.parent.mkdir(parents=True, exist_ok=True)
        with path_out.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
        if PBI_DIR.exists():
            shutil.copy2(path_out, PBI_DIR / path_out.name)

    print(f"Exportado {OUT_SHORTLIST.name}: {len(shortlist_rows)} filas (Oso + 11 candidatos)")
    print(f"Exportado {OUT_RADAR.name}: {len(radar_rows)} filas (ejes publicados)")
    print("\nJugador                | Club                 | Edad | Sim%  | Ancla | Fis  | Pas  | Tkl+Int | Lrg%")
    for r in shortlist_rows:
        print(
            f"{r['jugador']:<22} | {r['club']:<20} | {r['edad']:>4} | "
            f"{r['similitud_oso_pct']:>5.1f} | {r['indice_ancla']:>5.1f} | "
            f"{r['score_trabajo_fisico']:>4.1f} | {r['score_equilibrio_pase']:>4.1f} | "
            f"{r['tkl_plus_int_90']:>7.2f} | {r['balones_largos_pct']:>4.1f}"
        )


if __name__ == "__main__":
    main()
