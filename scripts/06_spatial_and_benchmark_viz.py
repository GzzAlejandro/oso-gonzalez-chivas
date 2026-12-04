"""
Etapa 3: Análisis Espacial Cuantitativo (Huella de Mediocentros, Efecto Ancla
y Blindaje de Zona 14 On/Off) + Generación de Mapas Tácticos en SVG Nativo.
"""

from __future__ import annotations

import html
import sqlite3
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
DB_PATH = BASE_DIR / "data" / "chivas_oso.db"
FIGURES_DIR = BASE_DIR / "docs" / "figures"
PROCESSED_DIR = BASE_DIR / "data" / "processed"


def calcular_tabla_huella_espacial(df_coords: pd.DataFrame) -> pd.DataFrame:
    """Calcula métricas espaciales y radio de dispersión por mediocentro de Chivas."""
    filas: list[dict[str, Any]] = []
    for (jug, rol), grp in df_coords.groupby(["jugador", "rol_mediocampo"]):
        if len(grp) < 150:
            continue
        std_x = float(grp["x"].std())
        std_y = float(grp["y"].std())
        radio = float(np.sqrt(std_x**2 + std_y**2))
        filas.append(
            {
                "jugador": jug,
                "rol": rol,
                "partidos_hm": grp["match_id"].nunique(),
                "toques": len(grp),
                "x_promedio_m": round(float(grp["x"].mean()), 1),
                "y_promedio_m": round(float(grp["y"].mean()), 1),
                "radio_dispersion_m": round(radio, 1),
                "pct_tercio_def": round(100.0 * (grp["x"] < 35).mean(), 1),
                "pct_tercio_med": round(100.0 * ((grp["x"] >= 35) & (grp["x"] < 70)).mean(), 1),
                "pct_tercio_of": round(100.0 * (grp["x"] >= 70).mean(), 1),
                "pct_carril_central": round(100.0 * (grp["carril_campo"] == "Carril Central").mean(), 1),
                "pct_zona_ancla": round(100.0 * grp["es_zona_ancla"].mean(), 1),
                "pct_zona_14_of": round(100.0 * grp["es_zona_14_ofensiva"].mean(), 1),
            }
        )
    return pd.DataFrame(filas).sort_values("toques", ascending=False).reset_index(drop=True)


def calcular_efecto_ancla_socios(df_coords: pd.DataFrame) -> pd.DataFrame:
    """Compara la altura espacial de los socios con Oso Titular vs Sin Oso Titular."""
    socios_clave = ["Omar Govea", "Luis Romo", "Brian Gutiérrez", "Efraín Álvarez", "Daniel Aguirre", "Diego Campillo"]
    sub = df_coords[df_coords["jugador"].isin(socios_clave)].copy()
    sub["contexto_oso"] = np.where(sub["oso_estatus_partido"] == "Titular", "Con Oso Titular", "Sin Oso Titular")

    filas: list[dict[str, Any]] = []
    for (jug, ctx), grp in sub.groupby(["jugador", "contexto_oso"]):
        if grp["match_id"].nunique() < 2:
            continue
        filas.append(
            {
                "jugador": jug,
                "contexto_oso": ctx,
                "partidos": grp["match_id"].nunique(),
                "toques": len(grp),
                "x_promedio_m": round(float(grp["x"].mean()), 1),
                "pct_tercio_def": round(100.0 * (grp["x"] < 35).mean(), 1),
                "pct_tercio_of": round(100.0 * (grp["x"] >= 70).mean(), 1),
                "pct_zona_14_of": round(100.0 * grp["es_zona_14_ofensiva"].mean(), 1),
            }
        )
    return pd.DataFrame(filas).sort_values(["jugador", "contexto_oso"]).reset_index(drop=True)


def calcular_blindaje_zona14(df_partidos: pd.DataFrame, df_tiros: pd.DataFrame) -> pd.DataFrame:
    """
    Calcula tasas de tiros concedidos, xGA y protección de Zona 14 por 90 minutos
    reales en cancha (On vs. Off) en los 91 partidos de Liga MX con shotmap.
    """
    mids_shot = set(df_tiros["match_id"].unique())
    part_shot = df_partidos[df_partidos["match_id"].isin(mids_shot)].copy()
    part_shot["min_on"] = part_shot["oso_minutos"].clip(upper=90)
    part_shot["min_off"] = 90 - part_shot["min_on"]

    tiros_riv = df_tiros[df_tiros["tipo_tiro"] == "Concedido (Rival)"].copy()

    filas: list[dict[str, Any]] = []
    alcances = [
        ("Global Liga MX (Ap24-Ap26)", ["Pre-Milito", "Era Milito"]),
        ("Era Milito (Ap25-Ap26)", ["Era Milito"]),
        ("Pre-Milito (Ap24-Cl25)", ["Pre-Milito"]),
    ]
    for alcance, eras in alcances:
        sub_p = part_shot[part_shot["era_dt"].isin(eras)]
        sub_t = tiros_riv[tiros_riv["era_dt"].isin(eras)]

        for flag, etiqueta in [(1, "Con Oso en Cancha (ON)"), (0, "Sin Oso en Cancha (OFF)")]:
            mins = int(sub_p["min_on"].sum()) if flag == 1 else int(sub_p["min_off"].sum())
            nineties = mins / 90.0 if mins > 0 else np.nan
            t_grp = sub_t[sub_t["oso_en_cancha_flag"] == flag]
            n_tiros = len(t_grp)
            xga = float(t_grp["xg"].sum())
            n_z14 = int(t_grp["es_zona_14"].sum())
            xga_z14 = float(t_grp.loc[t_grp["es_zona_14"] == 1, "xg"].sum())
            n_area = int(t_grp["dentro_area"].sum())

            filas.append(
                {
                    "alcance": alcance,
                    "estado_cancha": etiqueta,
                    "minutos_reales": mins,
                    "nineties": round(nineties, 1),
                    "tiros_concedidos": n_tiros,
                    "tiros_conc_p90": round(n_tiros / nineties, 2),
                    "xga_p90": round(xga / nineties, 2),
                    "xg_por_tiro": round(xga / n_tiros, 3) if n_tiros else np.nan,
                    "tiros_z14_p90": round(n_z14 / nineties, 2),
                    "xga_z14_p90": round(xga_z14 / nineties, 2),
                    "tiros_area_p90": round(n_area / nineties, 2),
                    "pct_bloqueados": round(100.0 * t_grp["es_bloqueado"].mean(), 1) if n_tiros else np.nan,
                }
            )
    return pd.DataFrame(filas)


def interpolar_color_calor(norm: float) -> str:
    """Mapea un valor normalizado [0, 1] a una paleta térmica institucional Chivas (Marino -> Rojo -> Dorado -> Blanco)."""
    paleta = [
        (0.00, (0, 27, 77)),
        (0.22, (0, 47, 122)),
        (0.46, (122, 11, 32)),
        (0.70, (200, 16, 46)),
        (0.88, (250, 204, 21)),
        (1.00, (255, 255, 255)),
    ]
    v = max(0.0, min(1.0, norm))
    for i in range(len(paleta) - 1):
        t0, c0 = paleta[i]
        t1, c1 = paleta[i + 1]
        if t0 <= v <= t1:
            f = (v - t0) / (t1 - t0) if t1 > t0 else 0.0
            r = int(c0[0] + f * (c1[0] - c0[0]))
            g = int(c0[1] + f * (c1[1] - c0[1]))
            b = int(c0[2] + f * (c1[2] - c0[2]))
            return f"rgb({r},{g},{b})"
    return "rgb(255,255,255)"


def calcular_densidad_suavizada(xs: np.ndarray, ys: np.ndarray, nx: int = 35, ny: int = 23) -> np.ndarray:
    """Calcula histograma 2D sobre 105x68m y aplica suavizado gaussiano puro en NumPy."""
    hist, _, _ = np.histogram2d(xs, ys, bins=[nx, ny], range=[[0, 105], [0, 68]])
    # Kernel gaussiano 5x5 para suavizado continuo sin depender de SciPy/Matplotlib
    ax_k = np.linspace(-2, 2, 5)
    kx, ky = np.meshgrid(ax_k, ax_k)
    kernel = np.exp(-(kx**2 + ky**2) / (2.0 * 1.15**2))
    kernel /= kernel.sum()

    pad = np.pad(hist, 2, mode="edge")
    suave = np.zeros_like(hist, dtype=float)
    for dx in range(5):
        for dy in range(5):
            suave += kernel[dx, dy] * pad[dx : dx + nx, dy : dy + ny]
    return suave


def svg_cancha_completa_elementos(ox: float, oy: float, escala: float) -> list[str]:
    """Genera los elementos SVG de una cancha 105x68m escalada en (ox, oy)."""
    w = 105.0 * escala
    h = 68.0 * escala
    el = [
        f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.5"/>',
        f'<line x1="{ox + 52.5*escala:.1f}" y1="{oy:.1f}" x2="{ox + 52.5*escala:.1f}" y2="{oy + h:.1f}" stroke="#94A3B8" stroke-width="1.1"/>',
        f'<circle cx="{ox + 52.5*escala:.1f}" cy="{oy + 34*escala:.1f}" r="{9.15*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.1"/>',
        f'<circle cx="{ox + 52.5*escala:.1f}" cy="{oy + 34*escala:.1f}" r="2.2" fill="#94A3B8"/>',
        # Áreas grande y chica
        f'<rect x="{ox:.1f}" y="{oy + 13.84*escala:.1f}" width="{16.5*escala:.1f}" height="{40.32*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.1"/>',
        f'<rect x="{ox:.1f}" y="{oy + 24.84*escala:.1f}" width="{5.5*escala:.1f}" height="{18.32*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.1"/>',
        f'<rect x="{ox + 88.5*escala:.1f}" y="{oy + 13.84*escala:.1f}" width="{16.5*escala:.1f}" height="{40.32*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.1"/>',
        f'<rect x="{ox + 99.5*escala:.1f}" y="{oy + 24.84*escala:.1f}" width="{5.5*escala:.1f}" height="{18.32*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.1"/>',
        # Divisiones por tercios
        f'<line x1="{ox + 35*escala:.1f}" y1="{oy:.1f}" x2="{ox + 35*escala:.1f}" y2="{oy + h:.1f}" stroke="#64748B" stroke-width="0.9" stroke-dasharray="4,4"/>',
        f'<line x1="{ox + 70*escala:.1f}" y1="{oy:.1f}" x2="{ox + 70*escala:.1f}" y2="{oy + h:.1f}" stroke="#64748B" stroke-width="0.9" stroke-dasharray="4,4"/>',
    ]
    return el


def generar_svg_mapas_calor(df_coords: pd.DataFrame) -> Path:
    """Genera el SVG comparativo 3 paneles del Oso vs Govea vs Brian Gutiérrez en paleta Chivas."""
    perfiles = [
        ('Fernando "Oso" González', "Ancla DM · Cobertura y Equilibrio", "#C8102E"),
        ("Omar Govea", "Organizador DM/CM · Salida y Construcción", "#FFFFFF"),
        ("Brian Gutiérrez", "Interior CM/AM · Ruptura Ofensiva", "#FACC15"),
    ]
    escala = 3.7
    cw = 105.0 * escala
    ch = 68.0 * escala
    nx, ny = 35, 23
    dx_m = 105.0 / nx
    dy_m = 68.0 / ny

    partes: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1320 465" font-family="Segoe UI, Arial, sans-serif">',
        '<rect width="1320" height="465" rx="10" fill="#00143D"/>',
        '<rect x="0" y="0" width="1320" height="4" fill="#C8102E"/>',
        '<rect x="0" y="4" width="1320" height="2" fill="#FACC15"/>',
        '<text x="1282" y="24" fill="#FACC15" font-size="10.5" font-weight="bold" letter-spacing="1.4" text-anchor="end">CHIVAS · LIGA MX</text>',
        '<text x="660" y="38" fill="#FFFFFF" font-size="19.5" font-weight="bold" text-anchor="middle">'
        'Mapa Táctico de Ocupación en Cancha (105 × 68 m) — El Rol del "Oso" Ancla vs. Socios de Chivas</text>',
    ]

    for idx, (jug, subtitulo, color) in enumerate(perfiles):
        ox = 38.0 + idx * (cw + 38.0)
        oy = 96.0
        partes.append(f'<text x="{ox + cw/2:.1f}" y="66" fill="#FFFFFF" font-size="14" font-weight="bold" text-anchor="middle">{html.escape(jug)}</text>')
        partes.append(f'<text x="{ox + cw/2:.1f}" y="84" fill="#CBD5E1" font-size="11.5" text-anchor="middle">{html.escape(subtitulo)}</text>')

        partes.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{cw:.1f}" height="{ch:.1f}" fill="#00205B"/>')
        sub = df_coords[df_coords["jugador"] == jug]
        if not sub.empty:
            suave = calcular_densidad_suavizada(sub["x"].to_numpy(), sub["y"].to_numpy(), nx=nx, ny=ny)
            vmax = float(suave.max()) if suave.max() > 0 else 1.0
            for ix in range(nx):
                for iy in range(ny):
                    norm = float(suave[ix, iy]) / vmax
                    if norm < 0.08:
                        continue
                    c_fill = interpolar_color_calor(norm)
                    op = min(0.90, 0.16 + 0.78 * norm)
                    rx = ox + ix * dx_m * escala
                    ry = oy + iy * dy_m * escala
                    partes.append(
                        f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{dx_m*escala + 0.4:.1f}" height="{dy_m*escala + 0.4:.1f}" '
                        f'fill="{c_fill}" fill-opacity="{op:.2f}"/>'
                    )

        # Líneas de cancha encima del calor
        partes.extend(svg_cancha_completa_elementos(ox, oy, escala))
        # Zona de Ancla central (25-65m x 18-50m)
        partes.append(
            f'<rect x="{ox + 25*escala:.1f}" y="{oy + 18*escala:.1f}" width="{40*escala:.1f}" height="{32*escala:.1f}" '
            f'fill="none" stroke="#FACC15" stroke-width="1.0" stroke-dasharray="3,3" stroke-opacity="0.75"/>'
        )

        if not sub.empty:
            mx, my = float(sub["x"].mean()), float(sub["y"].mean())
            sx, sy = float(sub["x"].std()), float(sub["y"].std())
            pct_ancla = 100.0 * float(sub["es_zona_ancla"].mean())
            partes.append(
                f'<ellipse cx="{ox + mx*escala:.1f}" cy="{oy + my*escala:.1f}" rx="{sx*escala:.1f}" ry="{sy*escala:.1f}" '
                f'fill="none" stroke="{color}" stroke-width="2.0" stroke-dasharray="6,4"/>'
            )
            cx_p = ox + mx * escala
            cy_p = oy + my * escala
            stroke_dot = "#00143D" if color == "#FFFFFF" else "#FFFFFF"
            partes.append(f'<circle cx="{cx_p:.1f}" cy="{cy_p:.1f}" r="7" fill="{color}" stroke="{stroke_dot}" stroke-width="2"/>')
            partes.append(
                f'<text x="{ox + cw/2:.1f}" y="{oy + ch + 22:.1f}" fill="#FFFFFF" font-size="11.5" text-anchor="middle">'
                f'Toques: {len(sub):,} ({sub["match_id"].nunique()} PJ)  |  Centroide: x={mx:.1f}m  |  Zona Ancla: {pct_ancla:.1f}%</text>'
            )

    partes.append(
        '<text x="660" y="444" fill="#CBD5E1" font-size="11" text-anchor="middle">'
        'Dirección de ataque: Izquierda → Derecha  |  Círculo central: Centroide promedio + Elipse ±1 DE  |  Fuente: FotMob Heatmaps (LMX CL26 + AP26)</text>'
    )
    partes.append("</svg>")
    out = FIGURES_DIR / "01_mapa_calor_mediocentros_chivas.svg"
    out.write_text("\n".join(partes), encoding="utf-8")
    return out


def generar_svg_blindaje_zona14(df_tiros: pd.DataFrame, tabla_z14: pd.DataFrame) -> Path:
    """Genera SVG comparativo de tiros concedidos en Era Milito (ON vs OFF) en paleta Chivas."""
    sub = df_tiros[(df_tiros["era_dt"] == "Era Milito") & (df_tiros["tipo_tiro"] == "Concedido (Rival)")].copy()
    escala = 7.4
    x_min = 58.0
    pw = (105.0 - x_min) * escala
    ph = 68.0 * escala

    partes: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 645" font-family="Segoe UI, Arial, sans-serif">',
        '<rect width="1120" height="645" rx="10" fill="#00143D"/>',
        '<rect x="0" y="0" width="1120" height="4" fill="#C8102E"/>',
        '<rect x="0" y="4" width="1120" height="2" fill="#FACC15"/>',
        '<text x="1084" y="23" fill="#FACC15" font-size="10.5" font-weight="bold" letter-spacing="1.4" text-anchor="end">CHIVAS · LIGA MX</text>',
        '<text x="560" y="38" fill="#FFFFFF" font-size="19.5" font-weight="bold" text-anchor="middle">'
        'Blindaje Defensivo en Era Milito: Tiros Concedidos y Protección de Zona 14 (ON vs. OFF)</text>',
    ]

    paneles = [
        (1, "Con Fernando 'Oso' González en Cancha (ON)", "#CBD5E1", 65.0),
        (0, "Sin Fernando 'Oso' González en Cancha (OFF)", "#C8102E", 660.0),
    ]
    for flag, titulo, color_tiro, ox in paneles:
        oy = 78.0
        partes.append(f'<text x="{ox + pw/2:.1f}" y="64" fill="#FFFFFF" font-size="14" font-weight="bold" text-anchor="middle">{html.escape(titulo)}</text>')
        # Medio campo
        partes.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{pw:.1f}" height="{ph:.1f}" fill="#00205B" stroke="#94A3B8" stroke-width="1.5"/>')
        # Área grande y chica (derecha = x=105)
        ax_area = ox + (105.0 - 16.5 - x_min) * escala
        ax_chica = ox + (105.0 - 5.5 - x_min) * escala
        partes.append(f'<rect x="{ax_area:.1f}" y="{oy + 13.84*escala:.1f}" width="{16.5*escala:.1f}" height="{40.32*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.3"/>')
        partes.append(f'<rect x="{ax_chica:.1f}" y="{oy + 24.84*escala:.1f}" width="{5.5*escala:.1f}" height="{18.32*escala:.1f}" fill="none" stroke="#94A3B8" stroke-width="1.3"/>')
        partes.append(f'<circle cx="{ox + (94.0 - x_min)*escala:.1f}" cy="{oy + 34.0*escala:.1f}" r="3" fill="#94A3B8"/>')

        # Zona 14 (x in [70, 88.5], y in [20, 48])
        z14_x = ox + (70.0 - x_min) * escala
        z14_y = oy + 20.0 * escala
        z14_w = 18.5 * escala
        z14_h = 28.0 * escala
        partes.append(
            f'<rect x="{z14_x:.1f}" y="{z14_y:.1f}" width="{z14_w:.1f}" height="{z14_h:.1f}" '
            f'fill="#C8102E" fill-opacity="0.16" stroke="#FACC15" stroke-width="1.7" stroke-dasharray="6,4"/>'
        )
        partes.append(f'<text x="{z14_x + z14_w/2:.1f}" y="{z14_y + 18:.1f}" fill="#FACC15" font-size="11.5" font-weight="bold" text-anchor="middle">ZONA 14</text>')

        grp = sub[(sub["oso_en_cancha_flag"] == flag) & (sub["x"] >= x_min)]
        for _, s_row in grp.sort_values("es_gol").iterrows():
            sx = ox + (float(s_row["x"]) - x_min) * escala
            sy = oy + float(s_row["y"]) * escala
            r_px = max(3.5, min(14.0, 3.0 + float(s_row["xg"]) * 24.0))
            if int(s_row["es_gol"]) == 1:
                partes.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r_px + 1.2:.1f}" fill="#FACC15" fill-opacity="0.95" stroke="#00143D" stroke-width="1.4"/>')
            else:
                op_dot = "0.48" if flag == 1 else "0.62"
                partes.append(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r_px:.1f}" fill="{color_tiro}" fill-opacity="{op_dot}" stroke="#FFFFFF" stroke-opacity="0.60" stroke-width="0.7"/>')

        fila = tabla_z14[(tabla_z14["alcance"] == "Era Milito (Ap25-Ap26)") & (tabla_z14["estado_cancha"].str.contains("ON" if flag == 1 else "OFF"))].iloc[0]
        partes.append(
            f'<text x="{ox + pw/2:.1f}" y="{oy + ph + 24:.1f}" fill="#FFFFFF" font-size="12" text-anchor="middle">'
            f'{fila["nineties"]} partidos eq. (90m)  |  Tiros/90: {fila["tiros_conc_p90"]}  |  xGA/90: {fila["xga_p90"]}</text>'
        )
        partes.append(
            f'<text x="{ox + pw/2:.1f}" y="{oy + ph + 44:.1f}" fill="#FACC15" font-size="12" font-weight="bold" text-anchor="middle">'
            f'Zona 14: {fila["tiros_z14_p90"]} tiros/90 ({fila["xga_z14_p90"]} xGA/90)  |  xG/Tiro: {fila["xg_por_tiro"]}</text>'
        )

    partes.append(
        '<text x="560" y="630" fill="#CBD5E1" font-size="11" text-anchor="middle">'
        'Círculos dorados = Goles concedidos  |  Tamaño proporcional al xG del disparo  |  Fuente: FotMob Shotmaps Liga MX (57 partidos Era Milito)</text>'
    )
    partes.append("</svg>")
    out = FIGURES_DIR / "02_mapa_blindaje_zona14_on_off.svg"
    out.write_text("\n".join(partes), encoding="utf-8")
    return out


def generar_svg_cuadrante_top50(df_agg: pd.DataFrame) -> Path:
    """Genera SVG de cuadrantes Trabajo Físico vs Equilibrio para 77 mediocentros de Liga MX en paleta Chivas."""
    sub = df_agg[df_agg["alcance"] == "Era Milito (Ap25-Ap26)"].copy()
    x0, y0, gw, gh = 95.0, 68.0, 830.0, 560.0

    def px(val: float) -> float:
        return x0 + (max(0.0, min(100.0, val)) / 100.0) * gw

    def py(val: float) -> float:
        return y0 + gh - (max(0.0, min(100.0, val)) / 100.0) * gh

    partes: list[str] = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 710" font-family="Segoe UI, Arial, sans-serif">',
        '<rect width="1000" height="710" rx="10" fill="#00143D"/>',
        '<rect x="0" y="0" width="1000" height="4" fill="#C8102E"/>',
        '<rect x="0" y="4" width="1000" height="2" fill="#FACC15"/>',
        '<text x="965" y="23" fill="#FACC15" font-size="10.5" font-weight="bold" letter-spacing="1.4" text-anchor="end">CHIVAS · LIGA MX</text>',
        '<text x="500" y="38" fill="#FFFFFF" font-size="18.5" font-weight="bold" text-anchor="middle">'
        'Benchmarking Liga MX (Era Milito, N=77 ≥ 900 min): Trabajo Físico vs. Equilibrio con Balón</text>',
        f'<rect x="{x0}" y="{y0}" width="{gw}" height="{gh}" fill="#00205B" stroke="#64748B" stroke-width="1.4"/>',
    ]

    # Líneas de referencia (25, 50, 75)
    for g in (25, 50, 75):
        dash = 'stroke-dasharray="5,5"' if g == 50 else 'stroke-opacity="0.40"'
        sw = "1.4" if g == 50 else "0.9"
        col = "#94A3B8" if g == 50 else "#1E3A5F"
        partes.append(f'<line x1="{px(g):.1f}" y1="{y0}" x2="{px(g):.1f}" y2="{y0+gh}" stroke="{col}" stroke-width="{sw}" {dash}/>')
        partes.append(f'<line x1="{x0}" y1="{py(g):.1f}" x2="{x0+gw}" y2="{py(g):.1f}" stroke="{col}" stroke-width="{sw}" {dash}/>')
        partes.append(f'<text x="{px(g):.1f}" y="{y0+gh+20}" fill="#CBD5E1" font-size="11" text-anchor="middle">{g}</text>')
        partes.append(f'<text x="{x0-10}" y="{py(g)+4:.1f}" fill="#CBD5E1" font-size="11" text-anchor="end">{g}</text>')

    # Etiquetas de cuadrantes en paleta Chivas
    partes.append(f'<text x="{x0+gw-14}" y="{y0+24}" fill="#FACC15" font-size="12" font-weight="bold" text-anchor="end">ANCLAS ÉLITE (Físico + Equilibrio)</text>')
    partes.append(f'<text x="{x0+14}" y="{y0+24}" fill="#FCA5A5" font-size="11.5" font-weight="bold" text-anchor="start">RECUPERADORES PUROS</text>')
    partes.append(f'<text x="{x0+gw-14}" y="{y0+gh-14}" fill="#CBD5E1" font-size="11.5" font-weight="bold" text-anchor="end">ORGANIZADORES / REGISTAS</text>')
    partes.append(f'<text x="{x0+14}" y="{y0+gh-14}" fill="#94A3B8" font-size="11.5" text-anchor="start">INTERIORES OFENSIVOS</text>')

    # Puntos Liga MX, Chivas y Oso
    for _, r in sub.iterrows():
        cx = px(float(r["score_equilibrio_pase"]))
        cy = py(float(r["score_trabajo_fisico"]))
        rad = max(4.2, min(11.0, float(r["minutos_totales"]) / 380.0))
        es_chv = r["ultimo_equipo"] == "Chivas"
        es_oso = int(r["es_oso_gonzalez"]) == 1

        if es_oso:
            partes.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="#C8102E" stroke="#FACC15" stroke-width="2.8"/>')
        elif es_chv:
            partes.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad+1.5:.1f}" fill="#FFFFFF" stroke="#C8102E" stroke-width="1.8"/>')
        else:
            partes.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="#64748B" fill-opacity="0.50" stroke="#94A3B8" stroke-width="0.8"/>')

    # Etiquetas seleccionadas
    destacados = sub[(sub["ranking_ancla"] <= 5) | (sub["ultimo_equipo"] == "Chivas")]
    for _, r in destacados.iterrows():
        cx = px(float(r["score_equilibrio_pase"]))
        cy = py(float(r["score_trabajo_fisico"]))
        es_oso = int(r["es_oso_gonzalez"]) == 1
        es_chv = r["ultimo_equipo"] == "Chivas"
        col_txt = "#FACC15" if es_oso else ("#FFFFFF" if es_chv else "#CBD5E1")
        fw = "bold" if (es_oso or es_chv) else "normal"
        dy = -14 if es_oso else (-10 if r["ranking_ancla"] in (1, 2, 10) else 15)
        partes.append(
            f'<text x="{cx + 8:.1f}" y="{cy + dy*0.4:.1f}" fill="{col_txt}" font-size="11" font-weight="{fw}">'
            f'{html.escape(r["jugador"])} (#{r["ranking_ancla"]})</text>'
        )

    partes.append(f'<text x="{x0 + gw/2}" y="{y0 + gh + 46}" fill="#FFFFFF" font-size="13" font-weight="bold" text-anchor="middle">Score Equilibrio y Seguridad de Pase (Percentil 0–100)</text>')
    partes.append(
        f'<text x="32" y="{y0 + gh/2}" fill="#FFFFFF" font-size="13" font-weight="bold" text-anchor="middle" '
        f'transform="rotate(-90 32 {y0 + gh/2})">Score Trabajo Físico y Destrucción (Percentil 0–100)</text>'
    )
    partes.append("</svg>")
    out = FIGURES_DIR / "03_cuadrante_ancla_top50_ligamx.svg"
    out.write_text("\n".join(partes), encoding="utf-8")
    return out


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        df_partidos = pd.read_sql_query("SELECT * FROM fact_chivas_partidos", conn)
        df_coords = pd.read_sql_query("SELECT * FROM fact_mediocentros_heatmap_coords", conn)
        df_tiros = pd.read_sql_query("SELECT * FROM fact_chivas_tiros_espacial", conn)
        df_agg = pd.read_sql_query("SELECT * FROM agg_ligamx_top_mediocentros", conn)

    t1 = calcular_tabla_huella_espacial(df_coords)
    t2 = calcular_efecto_ancla_socios(df_coords)
    t3 = calcular_blindaje_zona14(df_partidos, df_tiros)

    t1.to_csv(PROCESSED_DIR / "eda_huella_espacial_mediocentros.csv", index=False, encoding="utf-8-sig")
    t3.to_csv(PROCESSED_DIR / "eda_blindaje_zona14_on_off.csv", index=False, encoding="utf-8-sig")

    print("=== 1. HUELLA ESPACIAL DE MEDIOCENTROS DE CHIVAS (HEATMAPS REALES) ===")
    print(t1.to_string(index=False))

    print("\n=== 2. EFECTO ANCLA: POSICIÓN DE SOCIOS CON OSO TITULAR VS SIN OSO TITULAR ===")
    print(t2.to_string(index=False))

    print("\n=== 3. BLINDAJE DEFENSIVO Y PROTECCIÓN DE ZONA 14 (POR 90 MIN REALES EN CANCHA) ===")
    print(t3.to_string(index=False))

    f1 = generar_svg_mapas_calor(df_coords)
    f2 = generar_svg_blindaje_zona14(df_tiros, t3)
    f3 = generar_svg_cuadrante_top50(df_agg)
    print("\nMapas y gráficas vectoriales SVG generadas:")
    for f in (f1, f2, f3):
        print(f"  - {f}")


if __name__ == "__main__":
    main()
