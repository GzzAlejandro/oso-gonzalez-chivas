"""
Etapa 4 (Parte E): Genera la tabla desnormalizada (formato largo)
`fact_radar_mediocentros.csv` de 8 ejes simétricos (percentil 0-100 + valor real)
para el Gráfico de Radar comparativo en Power BI Desktop, incluyendo la referencia
sintética `Mediana Top 50 Liga MX` en cada alcance.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
SRC_CSV = BASE_DIR / "data" / "processed" / "agg_ligamx_top_mediocentros.csv"
OUT_PROCESSED = BASE_DIR / "data" / "processed" / "fact_radar_mediocentros.csv"
OUT_PBI = BASE_DIR / "powerbi" / "csv_para_powerbi" / "fact_radar_mediocentros.csv"

EJES_RADAR: list[tuple[int, str, str, str]] = [
    (1, "Entradas / 90", "entradas_per90", "entradas_per90_pct_rank"),
    (2, "Intercepciones / 90", "intercepciones_per90", "intercepciones_per90_pct_rank"),
    (3, "Acc. Defensivas / 90", "acciones_defensivas_per90", "acciones_defensivas_per90_pct_rank"),
    (4, "Recuperaciones / 90", "recuperaciones_per90", "recuperaciones_per90_pct_rank"),
    (5, "Pases Precisos / 90", "pases_precisos_per90", "pases_precisos_per90_pct_rank"),
    (6, "% Precisión Pase", "pases_cmp_pct", "pases_cmp_pct_pct_rank"),
    (7, "% Pase Largo", "balones_largos_pct", "balones_largos_pct_pct_rank"),
    (8, "Ocasiones Creadas / 90", "ocasiones_creadas_per90", "ocasiones_creadas_per90_pct_rank"),
]


def construir_tabla_radar() -> pd.DataFrame:
    df = pd.read_csv(SRC_CSV)
    filas: list[dict[str, Any]] = []

    for _, row in df.iterrows():
        for orden, eje, col_val, col_pct in EJES_RADAR:
            filas.append(
                {
                    "alcance": row["alcance"],
                    "player_id": int(row["player_id"]),
                    "jugador": row["jugador"],
                    "ultimo_equipo": row["ultimo_equipo"],
                    "arquetipo_tactico": row["arquetipo_tactico"],
                    "es_oso_gonzalez": int(row["es_oso_gonzalez"]),
                    "orden_eje": orden,
                    "eje_radar": eje,
                    "valor_real": round(float(row[col_val]), 2),
                    "percentil_0_100": round(float(row[col_pct]), 1),
                }
            )

    # Referencia sintética 1: Mediana del Top 50 Ancla en cada alcance
    for alcance, grp in df[df["en_top_50_ancla"] == 1].groupby("alcance"):
        for orden, eje, col_val, col_pct in EJES_RADAR:
            filas.append(
                {
                    "alcance": alcance,
                    "player_id": 0,
                    "jugador": "Mediana Top 50 Liga MX",
                    "ultimo_equipo": "Liga MX Top 50",
                    "arquetipo_tactico": "Referencia Top 50",
                    "es_oso_gonzalez": 0,
                    "orden_eje": orden,
                    "eje_radar": eje,
                    "valor_real": round(float(grp[col_val].median()), 2),
                    "percentil_0_100": round(float(grp[col_pct].median()), 1),
                }
            )

    # Referencia sintética 2: Promedio Élite del Top 5 Ancla en cada alcance
    for alcance, grp in df[df["ranking_ancla"] <= 5].groupby("alcance"):
        for orden, eje, col_val, col_pct in EJES_RADAR:
            filas.append(
                {
                    "alcance": alcance,
                    "player_id": -1,
                    "jugador": "Élite Top 5 Liga MX",
                    "ultimo_equipo": "Liga MX Top 5",
                    "arquetipo_tactico": "Referencia Top 5",
                    "es_oso_gonzalez": 0,
                    "orden_eje": orden,
                    "eje_radar": eje,
                    "valor_real": round(float(grp[col_val].mean()), 2),
                    "percentil_0_100": round(float(grp[col_pct].mean()), 1),
                }
            )

    out_df = pd.DataFrame(filas)
    return out_df.sort_values(["alcance", "es_oso_gonzalez", "jugador", "orden_eje"], ascending=[True, False, True, True]).reset_index(drop=True)


def main() -> None:
    df_radar = construir_tabla_radar()
    df_radar.to_csv(OUT_PROCESSED, index=False, encoding="utf-8-sig")
    if OUT_PBI.parent.exists():
        df_radar.to_csv(OUT_PBI, index=False, encoding="utf-8-sig")
    print(f"fact_radar_mediocentros generada: {len(df_radar)} filas | jugadores únicos: {df_radar['jugador'].nunique()} | ejes: {df_radar['eje_radar'].nunique()}")


if __name__ == "__main__":
    main()
