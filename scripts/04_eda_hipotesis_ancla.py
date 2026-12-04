"""
Etapa 2: Análisis Exploratorio de Datos (EDA), Auditoría de Sesgos Tácticos,
Pruebas Estadísticas No Paramétricas (Mann-Whitney U + Tamaño del Efecto + FDR)
y Radiografía de Fortalezas y Puntos Débiles frente al Top 50 de la Liga MX.
"""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "chivas_oso.db"
MATCHES_DIR = BASE_DIR / "data" / "raw" / "matches"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
CHIVAS_FOTMOB_ID = "7807"
OSO_FOTMOB_ID = "430764"


def hedges_g(g1: np.ndarray, g2: np.ndarray) -> float:
    """Calcula el tamaño del efecto Hedges' g (robusto ante muestras desbalanceadas)."""
    n1, n2 = len(g1), len(g2)
    if n1 < 2 or n2 < 2:
        return np.nan
    s1 = np.var(g1, ddof=1)
    s2 = np.var(g2, ddof=1)
    s_pooled = np.sqrt(((n1 - 1) * s1 + (n2 - 1) * s2) / (n1 + n2 - 2))
    if s_pooled == 0:
        return 0.0
    d = (np.mean(g1) - np.mean(g2)) / s_pooled
    correccion = 1.0 - (3.0 / (4.0 * (n1 + n2) - 9.0))
    return float(round(d * correccion, 3))


def comparar_grupos_no_parametrico(
    s1: pd.Series, s2: pd.Series, comparacion: str, metrica: str
) -> dict[str, Any]:
    """
    Ejecuta prueba Mann-Whitney U bilateral y calcula correlación rank-biserial (r)
    y Hedges' g. Evita suponer normalidad en muestras pequeñas o sesgadas.
    """
    a = s1.dropna().to_numpy(dtype=float)
    b = s2.dropna().to_numpy(dtype=float)
    n1, n2 = len(a), len(b)
    if n1 < 3 or n2 < 3:
        return {
            "comparacion": comparacion,
            "metrica": metrica,
            "n_grupo_a": n1,
            "n_grupo_b": n2,
            "mediana_a": round(float(np.median(a)), 2) if n1 else np.nan,
            "mediana_b": round(float(np.median(b)), 2) if n2 else np.nan,
            "media_a": round(float(np.mean(a)), 2) if n1 else np.nan,
            "media_b": round(float(np.mean(b)), 2) if n2 else np.nan,
            "u_stat": np.nan,
            "p_valor": np.nan,
            "rank_biserial_r": np.nan,
            "hedges_g": np.nan,
        }

    u_stat, p_val = stats.mannwhitneyu(a, b, alternative="two-sided")
    # Correlación rank-biserial positiva indica valores mayores en grupo A
    r_rb = (2.0 * u_stat) / (n1 * n2) - 1.0
    return {
        "comparacion": comparacion,
        "metrica": metrica,
        "n_grupo_a": n1,
        "n_grupo_b": n2,
        "mediana_a": round(float(np.median(a)), 2),
        "mediana_b": round(float(np.median(b)), 2),
        "media_a": round(float(np.mean(a)), 2),
        "media_b": round(float(np.mean(b)), 2),
        "u_stat": round(float(u_stat), 1),
        "p_valor": float(p_val),
        "rank_biserial_r": round(float(r_rb), 3),
        "hedges_g": hedges_g(a, b),
    }


def auditar_sesgo_oso_suplente(df_partidos: pd.DataFrame) -> pd.DataFrame:
    """
    Reconstruye el marcador exacto al minuto de ingreso de Fernando González
    en todos los partidos donde entró de cambio ('Suplente') para evaluar
    sesgo de estado del partido (game state).
    """
    suplentes = df_partidos[df_partidos["oso_estatus"] == "Suplente"].copy()
    filas: list[dict[str, Any]] = []

    for _, row in suplentes.iterrows():
        mid = row["match_id"]
        ruta = MATCHES_DIR / f"match_{mid}.json"
        if not ruta.exists():
            continue
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        lu = datos["content"]["lineup"]
        es_local = str(lu["homeTeam"]["id"]) == CHIVAS_FOTMOB_ID
        chv_lu = lu["homeTeam"] if es_local else lu["awayTeam"]
        oso_node = next((p for p in chv_lu.get("subs", []) if str(p.get("id")) == OSO_FOTMOB_ID), None)

        min_entrada = None
        if oso_node:
            sub_evs = oso_node.get("performance", {}).get("substitutionEvents", [])
            sub_in = next((e for e in sub_evs if e.get("type") == "subIn"), None)
            if sub_in:
                min_entrada = sub_in.get("time")
        if min_entrada is None and int(row["oso_minutos"] or 0) > 0:
            min_entrada = max(1, 90 - int(row["oso_minutos"]))

        # Reconstruir marcador antes de la entrada del Oso
        eventos = datos.get("content", {}).get("matchFacts", {}).get("events", {}).get("events", [])
        gf_al_entrar, gc_al_entrar = 0, 0
        if min_entrada is not None:
            for ev in eventos:
                if ev.get("type") == "Goal" and (ev.get("time") or 999) <= min_entrada:
                    if bool(ev.get("isHome")) == es_local:
                        gf_al_entrar += 1
                    else:
                        gc_al_entrar += 1

        if gf_al_entrar > gc_al_entrar:
            estado_entrada = "Ganando"
        elif gf_al_entrar < gc_al_entrar:
            estado_entrada = "Perdiendo"
        else:
            estado_entrada = "Empatando"

        filas.append(
            {
                "fecha": row["fecha"],
                "era_dt": row["era_dt"],
                "torneo_id": row["torneo_id"],
                "rival": row["rival"],
                "min_entrada": min_entrada,
                "oso_minutos": int(row["oso_minutos"]),
                "marcador_al_entrar": f"{gf_al_entrar}-{gc_al_entrar}",
                "estado_al_entrar": estado_entrada,
                "marcador_final": f"{row['goles_favor']}-{row['goles_contra']}",
                "gc_con_oso_en_cancha": int(row["goles_contra"]) - gc_al_entrar,
                "resultado": row["resultado"],
                "puntos": int(row["puntos"]),
            }
        )

    return pd.DataFrame(filas)


def ejecutar_pruebas_colectivas(df_partidos: pd.DataFrame) -> list[dict[str, Any]]:
    """Pruebas de hipótesis colectivas (On/Off, Eras y Doble Pivote)."""
    resultados: list[dict[str, Any]] = []

    # 1. Era Milito: Oso Titular vs Oso Ausente
    milito = df_partidos[df_partidos["era_dt"] == "Era Milito"]
    tit_m = milito[milito["oso_estatus"] == "Titular"]
    aus_m = milito[milito["oso_estatus"] == "Ausente"]
    for met in ["puntos", "goles_contra", "xga_contra", "posesion_pct"]:
        resultados.append(comparar_grupos_no_parametrico(tit_m[met], aus_m[met], "Milito: Titular vs Ausente", met))

    # 2. Era Milito vs Pre-Milito (Global y con Oso Titular)
    pre = df_partidos[df_partidos["era_dt"] == "Pre-Milito"]
    for met in ["puntos", "goles_favor", "goles_contra", "xga_contra"]:
        resultados.append(comparar_grupos_no_parametrico(milito[met], pre[met], "Era Milito vs Pre-Milito (Global)", met))

    # 3. Era Milito: Sociedad Oso + Omar Govea vs Resto con Oso Titular
    govea = tit_m[tit_m["pareja_mediocampo"] == "Oso + Omar Govea"]
    no_govea = tit_m[tit_m["pareja_mediocampo"] != "Oso + Omar Govea"]
    for met in ["puntos", "goles_favor", "goles_contra", "xga_contra"]:
        resultados.append(comparar_grupos_no_parametrico(govea[met], no_govea[met], "Milito: Oso+Govea vs Otros Socios", met))

    return resultados


def resumir_intra_chivas(df_logs: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, Any]]]:
    """
    Construye el comparativo ponderado por 90 minutos de todos los mediocampistas
    de Chivas (partidos >= 30 min para evitar explosión de denominadores) y corre
    pruebas Mann-Whitney U del Oso frente a sus socios directos.
    """
    validos = df_logs[df_logs["minutos"] >= 30].copy()
    validos["tkl_plus_int_p90"] = 90.0 * validos["tkl_plus_int"] / validos["minutos"]
    validos["acc_def_p90"] = 90.0 * validos["acciones_defensivas"] / validos["minutos"]
    validos["recup_p90"] = 90.0 * validos["recuperaciones"] / validos["minutos"]
    validos["ult_tercio_p90"] = 90.0 * validos["pases_ultimo_tercio"] / validos["minutos"]
    validos["ocasiones_p90"] = 90.0 * validos["ocasiones_creadas"] / validos["minutos"]
    validos["faltas_p90"] = 90.0 * validos["faltas_cometidas"] / validos["minutos"]

    resumen_rows: list[dict[str, Any]] = []
    for (jug, rol), grp in validos.groupby(["jugador", "rol_mediocampo"]):
        min_tot = int(grp["minutos"].sum())
        if min_tot < 360:
            continue
        att = grp["pases_att"].sum()
        terr_t = grp["duelos_terrestres_totales"].sum()
        aer_t = grp["duelos_aereos_totales"].sum()
        lb_t = grp["balones_largos_att"].sum()
        resumen_rows.append(
            {
                "jugador": jug,
                "rol": rol,
                "partidos_30m": len(grp),
                "titularidades": int(grp["titular"].sum()),
                "minutos": min_tot,
                "tkl_int_p90": round(90.0 * grp["tkl_plus_int"].sum() / min_tot, 2),
                "acc_def_p90": round(90.0 * grp["acciones_defensivas"].sum() / min_tot, 2),
                "recup_p90": round(90.0 * grp["recuperaciones"].sum() / min_tot, 2),
                "duelos_terr_pct": round(100.0 * grp["duelos_terrestres_ganados"].sum() / terr_t, 1) if terr_t else np.nan,
                "duelos_aer_pct": round(100.0 * grp["duelos_aereos_ganados"].sum() / aer_t, 1) if aer_t else np.nan,
                "pases_cmp_pct": round(100.0 * grp["pases_cmp"].sum() / att, 1) if att else np.nan,
                "ult_tercio_p90": round(90.0 * grp["pases_ultimo_tercio"].sum() / min_tot, 2),
                "largos_pct": round(100.0 * grp["balones_largos_cmp"].sum() / lb_t, 1) if lb_t else np.nan,
                "ocasiones_p90": round(90.0 * grp["ocasiones_creadas"].sum() / min_tot, 2),
                "faltas_p90": round(90.0 * grp["faltas_cometidas"].sum() / min_tot, 2),
                "rating_prom": round(float(grp["rating"].mean()), 2),
            }
        )

    df_resumen = pd.DataFrame(resumen_rows).sort_values("minutos", ascending=False).reset_index(drop=True)

    # Pruebas estadísticas del Oso vs compañeros principales
    pruebas_intra: list[dict[str, Any]] = []
    oso_df = validos[validos["jugador"] == 'Fernando "Oso" González']
    for rival_mc in ["Omar Govea", "Luis Romo", "Érick Gutiérrez", "Fernando Beltrán"]:
        sub_mc = validos[validos["jugador"] == rival_mc]
        for met in ["tkl_plus_int_p90", "acc_def_p90", "duelos_terrestres_pct", "pases_cmp_pct", "ult_tercio_p90", "ocasiones_p90"]:
            pruebas_intra.append(
                comparar_grupos_no_parametrico(oso_df[met], sub_mc[met], f"Intra-Chivas: Oso vs {rival_mc}", met)
            )

    return df_resumen, pruebas_intra


def diagnosticar_fortalezas_top50(df_agg: pd.DataFrame, alcance: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Compara al Oso frente a los Top 50 mediocentros del alcance indicado
    y clasifica cada métrica como Fortaleza Élite, Sólido, Promedio o Punto Débil.
    """
    sub = df_agg[df_agg["alcance"] == alcance].copy()
    top50 = sub[sub["ranking_ancla"] <= 50].copy()
    top10 = sub[sub["ranking_ancla"] <= 10].copy()
    oso = sub[sub["es_oso_gonzalez"] == 1].iloc[0]

    metricas_eval = [
        ("entradas_per90", "Entradas / 90", "Trabajo Físico", True),
        ("intercepciones_per90", "Intercepciones / 90", "Trabajo Físico", True),
        ("tkl_plus_int_per90", "Entradas + Interc. / 90", "Trabajo Físico", True),
        ("acciones_defensivas_per90", "Acciones Defensivas / 90", "Trabajo Físico", True),
        ("recuperaciones_per90", "Recuperaciones / 90", "Trabajo Físico", True),
        ("pases_cmp_pct", "% Precisión de Pase", "Equilibrio y Pase", True),
        ("pases_precisos_per90", "Pases Precisos / 90", "Equilibrio y Pase", True),
        ("balones_largos_pct", "% Efectividad Pase Largo", "Equilibrio y Pase", True),
        ("faltas_cometidas_per90", "Faltas Cometidas / 90 (menor=mejor)", "Disciplina", False),
        ("ocasiones_creadas_per90", "Ocasiones Creadas / 90", "Progresión / Ataque", True),
        ("xa_per90", "xA (Asist. Esperadas) / 90", "Progresión / Ataque", True),
        ("regates_exitosos_per90", "Regates Exitosos / 90", "Progresión / Ataque", True),
        ("recuperaciones_ultimo_tercio_per90", "Recup. Último Tercio / 90", "Presión Alta", True),
        ("rating", "Rating FotMob", "Rendimiento Global", True),
    ]

    diag_rows: list[dict[str, Any]] = []
    for col, nombre_legible, pilar, mayor_es_mejor in metricas_eval:
        val_oso = float(oso[col])
        med_top50 = float(top50[col].median())
        med_top10 = float(top10[col].median())

        # Percentil dentro de los Top 50 (o universo calificado)
        pct_top50 = float((top50[col] <= val_oso).mean() * 100.0) if mayor_es_mejor else float((top50[col] >= val_oso).mean() * 100.0)
        pct_univ = float(oso[f"{col}_pct_rank"]) if mayor_es_mejor else float(100.0 - oso[f"{col}_pct_rank"])

        if pct_univ >= 75:
            diag = "Fortaleza Élite"
        elif pct_univ >= 50:
            diag = "Sólido / Sobre Mediana"
        elif pct_univ >= 35:
            diag = "Competitivo / Promedio"
        else:
            diag = "Punto Débil / Área de Mejora"

        diag_rows.append(
            {
                "alcance": alcance,
                "pilar": pilar,
                "metrica": nombre_legible,
                "oso_valor": round(val_oso, 2),
                "mediana_top50": round(med_top50, 2),
                "mediana_top10": round(med_top10, 2),
                "brecha_vs_top50": round(val_oso - med_top50, 2),
                "percentil_liga": round(pct_univ, 1),
                "percentil_en_top50": round(pct_top50, 1),
                "diagnostico": diag,
            }
        )

    return sub, pd.DataFrame(diag_rows)


def main() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        df_partidos = pd.read_sql_query("SELECT * FROM fact_chivas_partidos", conn)
        df_logs_chv = pd.read_sql_query("SELECT * FROM fact_chivas_mediocentros_logs", conn)
        df_agg = pd.read_sql_query("SELECT * FROM agg_ligamx_top_mediocentros", conn)

    # 1. Auditoría de game state cuando Oso es suplente
    df_supl = auditar_sesgo_oso_suplente(df_partidos)
    print("=== 1. AUDITORÍA OSO SUPLENTE (GAME STATE AL ENTRAR) ===")
    print(df_supl.to_string(index=False))
    print("\nResumen estado al entrar por Era:")
    print(
        df_supl.groupby(["era_dt", "estado_al_entrar"])
        .agg(partidos=("puntos", "count"), ppp=("puntos", "mean"), gc_con_oso=("gc_con_oso_en_cancha", "sum"))
        .round(2)
        .to_string()
    )

    # 2. Comparativa Intra-Chivas y pruebas estadísticas
    df_intra, pruebas_intra = resumir_intra_chivas(df_logs_chv)
    print("\n=== 2. COMPARATIVA INTRA-CHIVAS (PARTIDOS >= 30 MIN) ===")
    print(df_intra.to_string(index=False))

    pruebas_totales = ejecutar_pruebas_colectivas(df_partidos) + pruebas_intra
    df_tests = pd.DataFrame(pruebas_totales)
    mask_p = df_tests["p_valor"].notna()
    df_tests["p_adj_fdr"] = np.nan
    df_tests["significativo_fdr_05"] = False
    if mask_p.sum() > 0:
        rej, p_adj, _, _ = multipletests(df_tests.loc[mask_p, "p_valor"], method="fdr_bh")
        df_tests.loc[mask_p, "p_adj_fdr"] = np.round(p_adj, 4)
        df_tests.loc[mask_p, "significativo_fdr_05"] = rej
    df_tests["p_valor"] = df_tests["p_valor"].round(4)
    df_tests.to_csv(PROCESSED_DIR / "eda_statistical_tests.csv", index=False, encoding="utf-8-sig")

    print("\n=== 3. PRUEBAS ESTADÍSTICAS CON SIGNIFICANCIA (FDR < 0.10 o |r| >= 0.30) ===")
    destacadas = df_tests[(df_tests["p_adj_fdr"] < 0.10) | (df_tests["rank_biserial_r"].abs() >= 0.30)]
    print(destacadas[["comparacion", "metrica", "n_grupo_a", "n_grupo_b", "mediana_a", "mediana_b", "p_valor", "p_adj_fdr", "rank_biserial_r", "hedges_g"]].to_string(index=False))

    # 3. Benchmarking Top 50 Liga MX (Era Milito y Global)
    sub_milito, diag_milito = diagnosticar_fortalezas_top50(df_agg, "Era Milito (Ap25-Ap26)")
    sub_global, diag_global = diagnosticar_fortalezas_top50(df_agg, "Global (Ap24-Ap26)")
    df_diag = pd.concat([diag_milito, diag_global], ignore_index=True)
    df_diag.to_csv(PROCESSED_DIR / "eda_oso_diagnostico_top50.csv", index=False, encoding="utf-8-sig")

    print("\n=== 4A. TOP 20 ÍNDICE DE ANCLA (50% FÍSICO / 50% EQUILIBRIO) - ERA MILITO (N={}) ===".format(len(sub_milito)))
    cols_rank = ["ranking_ancla", "jugador", "ultimo_equipo", "posicion_perfil", "minutos_totales", "indice_ancla_global", "score_trabajo_fisico", "score_equilibrio_pase", "score_progresion_ofensiva", "tkl_plus_int_per90", "pases_cmp_pct", "arquetipo_tactico"]
    print(sub_milito[cols_rank].head(20).to_string(index=False))
    print("\nPosición del Oso y compañeros en Era Milito:")
    print(sub_milito[sub_milito["ultimo_equipo"] == "Chivas"][cols_rank].to_string(index=False))

    print("\n=== 4B. TOP 15 + POSICIÓN DEL OSO - GLOBAL AP24-AP26 (N={}) ===".format(len(sub_global)))
    print(sub_global[cols_rank].head(15).to_string(index=False))
    print(sub_global[sub_global["ultimo_equipo"] == "Chivas"][cols_rank].to_string(index=False))

    print("\n=== 5. RADIOGRAFÍA DE FORTALEZAS Y PUNTOS DÉBILES VS TOP 50 LIGA MX (ERA MILITO) ===")
    print(diag_milito.drop(columns=["alcance"]).to_string(index=False))


if __name__ == "__main__":
    main()
