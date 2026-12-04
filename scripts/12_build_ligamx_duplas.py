"""
Construye `agg_ligamx_duplas_mediocentros.csv` comparando el doble pivote principal
(top 2 mediocentros por minutos reales jugados en cada club) a lo largo de los 19 clubes
de Liga MX en tres alcances:
  - Era Milito (Ap25-Ap26)
  - Pre-Milito (Ap24-Cl25)
  - Global (Ap24-Ap26)

Solo utiliza librería estándar de Python para compatibilidad total sin dependencias externas.
"""

from __future__ import annotations

import csv
import shutil
from collections import defaultdict
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[1]
SRC_CSV = BASE_DIR / "data" / "processed" / "fact_ligamx_mediocentros.csv"
OUT_CSV = BASE_DIR / "data" / "processed" / "agg_ligamx_duplas_mediocentros.csv"
PBI_CSV = BASE_DIR / "powerbi" / "csv_para_powerbi" / "agg_ligamx_duplas_mediocentros.csv"

NORM_CLUB = {
    "Atlético San Luis": "Atlético de San Luis",
    "Club Tijuana": "Tijuana",
    "Mazatlán": "Mazatlán FC",
    "Querétaro": "Querétaro FC",
    "América": "CF América",
}

# Excluir defensas centrales/líberos listados puntualmente como MC en FotMob:
# - Luis Romo (921174) actuó como central/líbero en Chivas con Milito (solo 5 PJ junto al Oso en medio vs 33 de Omar Govea).
# - Willer Ditta (965205) es defensa central puro en Cruz Azul.
EXCLUIR_NO_PIVOTES: set[tuple[str, str]] = {
    ("Chivas", "921174"),
    ("Cruz Azul", "965205"),
}

METRICAS = (
    "indice_ancla_global",
    "pases_precisos_per90",
    "pases_cmp_pct",
    "tkl_plus_int_per90",
    "acciones_defensivas_per90",
    "ocasiones_creadas_per90",
)

FIELDNAMES = [
    "dupla_alcance_id",
    "alcance",
    "club",
    "es_chivas",
    "jugador_1",
    "jugador_2",
    "dupla_nombre",
    "dupla_corta",
    "minutos_combinados",
    "indice_ancla_dupla",
    "pases_precisos_90_dupla",
    "pases_cmp_pct_dupla",
    "tkl_plus_int_90_dupla",
    "acciones_defensivas_90_dupla",
    "ocasiones_creadas_90_dupla",
    "ranking_ancla_dupla",
    "ranking_pases_dupla",
    "ranking_tkl_dupla",
]


def apellido_corto(player_id: str, jugador: str) -> str:
    """Devuelve etiqueta corta legible para el nombre compuesto de la dupla."""
    if player_id == "430764" or "Oso" in jugador:
        return "Oso"
    if player_id == "497838":
        return "Guti"
    partes = jugador.strip().split()
    return partes[-1] if partes else jugador


def asignar_ranking_min(rows: list[dict[str, Any]], value_key: str, rank_key: str) -> None:
    """Asigna ranking descendente (1 = mayor valor) con desempate tipo 'min'."""
    valores_ord = sorted((float(r[value_key]) for r in rows), reverse=True)
    for r in rows:
        val = float(r[value_key])
        r[rank_key] = valores_ord.index(val) + 1


def construir_alcance(rows_src: list[dict[str, str]], nombre_alcance: str, era_filtro: str | None) -> list[dict[str, Any]]:
    """Agrupa por (club, player_id) ponderando por minutos y construye las duplas por club."""
    agrupado: dict[tuple[str, str], dict[str, Any]] = {}

    for row in rows_src:
        if era_filtro is not None and row["era_dt"] != era_filtro:
            continue
        club = NORM_CLUB.get(row["equipo"].strip(), row["equipo"].strip())
        pid = str(row["player_id"]).strip()
        if (club, pid) in EXCLUIR_NO_PIVOTES:
            continue
        mins = int(float(row["minutos"]))
        clave = (club, pid)

        if clave not in agrupado:
            agrupado[clave] = {
                "club": club,
                "player_id": pid,
                "jugador": row["jugador"].strip(),
                "min": 0,
                "sum_w": defaultdict(float),
                "sum_m": defaultdict(int),
            }
        rec = agrupado[clave]
        rec["jugador"] = row["jugador"].strip()
        rec["min"] += mins
        for met in METRICAS:
            raw_v = row.get(met, "")
            if raw_v is not None and str(raw_v).strip() != "":
                rec["sum_w"][met] += float(raw_v) * mins
                rec["sum_m"][met] += mins

    por_club: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in agrupado.values():
        proms: dict[str, float] = {}
        for met in METRICAS:
            m_tot = rec["sum_m"][met]
            proms[met] = (rec["sum_w"][met] / m_tot) if m_tot > 0 else 0.0
        por_club[rec["club"]].append(
            {
                "club": rec["club"],
                "player_id": rec["player_id"],
                "jugador": rec["jugador"],
                "min": rec["min"],
                **proms,
            }
        )

    duplas: list[dict[str, Any]] = []
    for club, candidatos in sorted(por_club.items()):
        candidatos.sort(key=lambda x: (-x["min"], -x["indice_ancla_global"], x["jugador"]))
        if len(candidatos) < 2:
            continue
        a, b = candidatos[0], candidatos[1]
        c_a = apellido_corto(a["player_id"], a["jugador"])
        c_b = apellido_corto(b["player_id"], b["jugador"])
        if club == "Chivas":
            # Priorizar "Oso" primero en la etiqueta corta si forma parte de la dupla
            if c_b == "Oso" and c_a != "Oso":
                c_a, c_b = c_b, c_a

        duplas.append(
            {
                "dupla_alcance_id": f"{club}_{nombre_alcance}",
                "alcance": nombre_alcance,
                "club": club,
                "es_chivas": 1 if club == "Chivas" else 0,
                "jugador_1": a["jugador"],
                "jugador_2": b["jugador"],
                "dupla_nombre": f"{a['jugador']} + {b['jugador']}",
                "dupla_corta": f"{club} ({c_a} + {c_b})",
                "minutos_combinados": int(a["min"] + b["min"]),
                "indice_ancla_dupla": round((a["indice_ancla_global"] + b["indice_ancla_global"]) / 2.0, 1),
                "pases_precisos_90_dupla": round(a["pases_precisos_per90"] + b["pases_precisos_per90"], 1),
                "pases_cmp_pct_dupla": round((a["pases_cmp_pct"] + b["pases_cmp_pct"]) / 2.0, 1),
                "tkl_plus_int_90_dupla": round(a["tkl_plus_int_per90"] + b["tkl_plus_int_per90"], 2),
                "acciones_defensivas_90_dupla": round(
                    a["acciones_defensivas_per90"] + b["acciones_defensivas_per90"], 2
                ),
                "ocasiones_creadas_90_dupla": round(
                    a["ocasiones_creadas_per90"] + b["ocasiones_creadas_per90"], 2
                ),
            }
        )

    assert len(duplas) <= 19, f"Clubes duplicados o >19 en {nombre_alcance}: {len(duplas)}"
    asignar_ranking_min(duplas, "indice_ancla_dupla", "ranking_ancla_dupla")
    asignar_ranking_min(duplas, "pases_precisos_90_dupla", "ranking_pases_dupla")
    asignar_ranking_min(duplas, "tkl_plus_int_90_dupla", "ranking_tkl_dupla")
    duplas.sort(key=lambda r: (r["ranking_ancla_dupla"], -r["pases_precisos_90_dupla"], r["club"]))
    return duplas


def main() -> None:
    with SRC_CSV.open("r", encoding="utf-8-sig", newline="") as f:
        rows_src = list(csv.DictReader(f))

    alcances = [
        ("Era Milito (Ap25-Ap26)", "Era Milito"),
        ("Pre-Milito (Ap24-Cl25)", "Pre-Milito"),
        ("Global (Ap24-Ap26)", None),
    ]
    todas: list[dict[str, Any]] = []
    for nombre_alcance, era_filtro in alcances:
        bloque = construir_alcance(rows_src, nombre_alcance, era_filtro)
        todas.extend(bloque)

        chv = next((r for r in bloque if r["es_chivas"] == 1), None)
        print(f"\n=== {nombre_alcance} (N={len(bloque)} clubes) ===")
        if chv:
            print(
                f"CHIVAS -> {chv['dupla_corta']} | Ancla={chv['indice_ancla_dupla']} (#{chv['ranking_ancla_dupla']}) "
                f"| Pases90={chv['pases_precisos_90_dupla']} (#{chv['ranking_pases_dupla']}) "
                f"| Prec={chv['pases_cmp_pct_dupla']}% | Tkl+Int={chv['tkl_plus_int_90_dupla']} (#{chv['ranking_tkl_dupla']})"
            )
        if nombre_alcance == "Era Milito (Ap25-Ap26)":
            print("Rk | Club                 | Dupla                                   | Ancla | Pas90 | Prec% | Tkl+Int | Min")
            for r in bloque:
                print(
                    f"{r['ranking_ancla_dupla']:>2} | {r['club']:<20} | {r['dupla_nombre']:<39} | "
                    f"{r['indice_ancla_dupla']:>5.1f} | {r['pases_precisos_90_dupla']:>5.1f} | "
                    f"{r['pases_cmp_pct_dupla']:>5.1f} | {r['tkl_plus_int_90_dupla']:>7.2f} | {r['minutos_combinados']:>5}"
                )

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(todas)

    if PBI_CSV.parent.exists():
        shutil.copy2(OUT_CSV, PBI_CSV)
    print(f"\nExportado: {OUT_CSV} ({len(todas)} filas) y copiado a {PBI_CSV}")


if __name__ == "__main__":
    main()
