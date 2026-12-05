"""
Generador de Laminas Editoriales de Inteligencia Deportiva — Club Deportivo Guadalajara.

Construye 5 visualizaciones de estandar profesional (300 DPI) con mplsoccer,
scipy, adjustText y highlight_text usando estrictamente los CSVs verificados
en data/processed/ (92 partidos oficiales de Liga MX, Ap24-Ap26).
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from adjustText import adjust_text
from highlight_text import fig_text
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Ellipse, FancyBboxPatch
from mplsoccer import Pitch, PyPizza, VerticalPitch
from PIL import Image

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed"
ASSETS_DIR = BASE_DIR / "docs" / "assets"
FIGURES_DIR = BASE_DIR / "docs" / "figures"
FIGURES_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# Paleta Oficial Calibrada — Dossier Tecnico Rojiblanco (Modo Editorial Claro)
# ---------------------------------------------------------------------------
BG_PAPER = "#FAF9F6"
BG_WHITE = "#FFFFFF"
PITCH_BG = "#F2F4F0"
PITCH_LINE = "#64748B"
GRID_LINE = "#E2E8F0"

CHIVAS_RED = "#C8102E"
CHIVAS_RED_SOFT = "#F3D1D7"
CHIVAS_NAVY = "#00205B"
CHIVAS_NAVY_SOFT = "#CBD8EC"
CHIVAS_GOLD = "#B8860B"
CHIVAS_GOLD_SOFT = "#F1E3BE"

INK_PRIMARY = "#0F172A"
INK_SECONDARY = "#475569"
INK_MUTED = "#94A3B8"

FONT_DISPLAY = "Franklin Gothic Demi"
FONT_BODY = "Segoe UI"


def configurar_estilo_global() -> None:
    """Configura tipografia y acabados limpios globales de Matplotlib."""
    mpl.rcParams.update(
        {
            "figure.facecolor": BG_PAPER,
            "axes.facecolor": BG_WHITE,
            "savefig.facecolor": BG_PAPER,
            "font.family": FONT_BODY,
            "text.color": INK_PRIMARY,
            "axes.edgecolor": GRID_LINE,
            "axes.linewidth": 0.9,
            "xtick.color": INK_SECONDARY,
            "ytick.color": INK_SECONDARY,
            "axes.unicode_minus": False,
        }
    )


def agregar_marco_y_escudo(
    fig: plt.Figure,
    titulo: str,
    subtitulo: str,
    highlight_props: list[dict] | None = None,
    pie_izquierdo: str = "",
    pie_derecho: str = "CDG · Inteligencia Deportiva | Proyecto independiente",
) -> None:
    """Aplica la firma visual rojiblanca: lomo de 5 franjas, titulo editorial y escudo."""
    ax_frame = fig.add_axes([0, 0, 1, 1], zorder=-10)
    ax_frame.set_axis_off()
    ax_frame.set_xlim(0, 1)
    ax_frame.set_ylim(0, 1)

    # 5 franjas verticales rojiblancas en el lomo izquierdo
    stripe_w = 0.0038
    for i in range(5):
        col = CHIVAS_RED if i % 2 == 0 else BG_WHITE
        ax_frame.add_patch(
            plt.Rectangle((i * stripe_w, 0.02), stripe_w, 0.96, facecolor=col, edgecolor="none")
        )
    # Filete superior marino + regla dorada fina
    ax_frame.add_patch(plt.Rectangle((0.02, 0.986), 0.96, 0.006, facecolor=CHIVAS_NAVY, edgecolor="none"))
    ax_frame.add_patch(plt.Rectangle((0.02, 0.982), 0.96, 0.002, facecolor=CHIVAS_GOLD, edgecolor="none"))

    # Escudo Chivas en esquina superior derecha
    crest_path = ASSETS_DIR / "chivas_7807.png"
    if crest_path.exists():
        img = Image.open(crest_path).convert("RGBA")
        imagebox = OffsetImage(img, zoom=0.25)
        ab = AnnotationBbox(
            imagebox,
            (0.962, 0.922),
            xycoords="figure fraction",
            frameon=False,
            box_alignment=(0.5, 0.5),
            zorder=10,
        )
        fig.add_artist(ab)

    # Titulo principal
    fig.text(
        0.036,
        0.950,
        titulo,
        fontfamily=FONT_DISPLAY,
        fontsize=20.0,
        color=CHIVAS_NAVY,
        ha="left",
        va="top",
    )

    # Subtitulo
    if highlight_props and "<" in subtitulo:
        fig_text(
            x=0.036,
            y=0.903,
            s=subtitulo,
            fig=fig,
            fontsize=11.0,
            color=INK_SECONDARY,
            highlight_textprops=highlight_props,
            ha="left",
            va="top",
        )
    else:
        fig.text(
            0.036,
            0.903,
            subtitulo,
            fontsize=11.0,
            color=INK_SECONDARY,
            ha="left",
            va="top",
        )

    # Linea divisoria inferior + pie tecnico
    ax_frame.plot([0.036, 0.964], [0.052, 0.052], color=GRID_LINE, linewidth=1.0)
    if pie_izquierdo:
        fig.text(0.036, 0.028, pie_izquierdo, fontsize=8.8, color=INK_SECONDARY, ha="left", va="center")
    if pie_derecho:
        fig.text(0.964, 0.028, pie_derecho, fontsize=8.8, color=CHIVAS_NAVY, fontweight="semibold", ha="right", va="center")


# ===========================================================================
# LAMINA 1: Ocupacion Tactica del Mediocampo de Chivas (mplsoccer.Pitch + KDE)
# ===========================================================================
def generar_lamina_01_ocupacion() -> Path:
    df_coords = pd.read_csv(DATA_DIR / "fact_mediocentros_heatmap_coords.csv")
    df_huella = pd.read_csv(DATA_DIR / "eda_huella_espacial_mediocentros.csv")

    perfiles = [
        (
            'Fernando "Oso" González',
            "Oso González · Ancla DM",
            CHIVAS_RED,
            [BG_PAPER, "#F5D0D6", "#DF556B", CHIVAS_RED],
        ),
        (
            "Omar Govea",
            "Omar Govea · Organizador DM/CM",
            CHIVAS_NAVY,
            [BG_PAPER, "#D2DEEE", "#4C6FA5", CHIVAS_NAVY],
        ),
        (
            "Brian Gutiérrez",
            "Brian Gutiérrez · Interior CM/AM",
            "#9A6F09",
            [BG_PAPER, "#F6E9C8", "#D9A834", "#9A6F09"],
        ),
    ]

    fig = plt.figure(figsize=(15.6, 6.7), dpi=300)
    gs = gridspec.GridSpec(1, 3, left=0.036, right=0.964, top=0.79, bottom=0.14, wspace=0.09)

    pitch = Pitch(
        pitch_type="custom",
        pitch_length=105,
        pitch_width=68,
        pitch_color=PITCH_BG,
        line_color=PITCH_LINE,
        linewidth=1.15,
        line_zorder=3,
        positional=True,
        positional_color="#CBD5E1",
        positional_alpha=0.55,
        positional_linewidth=0.75,
        positional_linestyle=":",
        corner_arcs=True,
        goal_type="box",
        pad_left=2.5,
        pad_right=2.5,
        pad_bottom=3.0,
        pad_top=6.2,
    )

    for idx, (jug, encabezado, color, cmap_colors) in enumerate(perfiles):
        ax = fig.add_subplot(gs[0, idx])
        pitch.draw(ax=ax)

        sub = df_coords[df_coords["jugador"] == jug]
        row_h = df_huella[df_huella["jugador"] == jug].iloc[0]
        cmap = LinearSegmentedColormap.from_list(f"cmap_{idx}", cmap_colors, N=256)

        pitch.kdeplot(
            sub["x"],
            sub["y"],
            ax=ax,
            fill=True,
            levels=45,
            thresh=0.06,
            cut=4,
            cmap=cmap,
            alpha=0.86,
            zorder=2,
        )

        # Zona Ancla delimitada (25-65m x 18-50m)
        pitch.polygon(
            [[(25, 18), (65, 18), (65, 50), (25, 50)]],
            ax=ax,
            facecolor="none",
            edgecolor=CHIVAS_GOLD,
            linewidth=1.35,
            linestyle="--",
            zorder=4,
        )

        mx = float(row_h["x_promedio_m"])
        my = float(row_h["y_promedio_m"])
        sx = float(sub["x"].std())
        sy = float(sub["y"].std())

        elipse = Ellipse(
            (mx, my),
            width=2.0 * sx,
            height=2.0 * sy,
            edgecolor=color,
            facecolor="none",
            linewidth=1.8,
            alpha=0.88,
            zorder=4.5,
        )
        ax.add_patch(elipse)
        ax.plot([mx, mx], [0, 68], color=color, linewidth=1.3, linestyle=":", alpha=0.85, zorder=4.2)

        ax.scatter([mx], [my], s=115, facecolor=color, edgecolor=BG_WHITE, linewidth=2.2, zorder=6)
        ax.text(
            mx,
            70.4,
            f"x̄ = {mx:.1f} m",
            fontsize=9.2,
            fontweight="bold",
            color=color,
            ha="center",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.20", facecolor=BG_WHITE, edgecolor=color, linewidth=0.9, alpha=0.96),
            zorder=7,
        )

        ax.set_title(encabezado, fontfamily=FONT_DISPLAY, fontsize=12.8, color=INK_PRIMARY, pad=10)

        toques = int(row_h["toques"])
        pj = int(row_h["partidos_hm"])
        z_ancla = float(row_h["pct_zona_ancla"])
        z_of = float(row_h["pct_tercio_of"])
        ax.text(
            52.5,
            -4.6,
            f"{toques:,} toques ({pj} PJ)  ·  Zona Ancla: {z_ancla:.1f}%  ·  Tercio Of.: {z_of:.1f}%",
            fontsize=9.1,
            color=INK_PRIMARY,
            fontweight="semibold",
            ha="center",
            va="top",
        )

    agregar_marco_y_escudo(
        fig=fig,
        titulo="Mapa Táctico de Ocupación en el Mediocampo de Chivas",
        subtitulo="Comparativa espacial (105 × 68 m): <Oso González> custodia la base, <Omar Govea> conecta la salida y <Brian Gutiérrez> rompe al tercio final",
        highlight_props=[
            {"color": CHIVAS_RED, "fontweight": "bold"},
            {"color": CHIVAS_NAVY, "fontweight": "bold"},
            {"color": "#9A6F09", "fontweight": "bold"},
        ],
        pie_izquierdo="Ataque ->  |  Círculo = centroide promedio (x̄) + elipse ±1 SD  |  Recuadro dorado = Zona Ancla (25–65 m × 18–50 m)  |  Fuente: FotMob Heatmaps",
    )

    out = FIGURES_DIR / "01_ocupacion_tactica_mediocampo.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# ===========================================================================
# LAMINA 2: Blindaje Defensivo en Zona 14 (VerticalPitch half=True + Mirror)
# ===========================================================================
def generar_lamina_02_zona14() -> Path:
    df_tiros = pd.read_csv(DATA_DIR / "fact_chivas_tiros_espacial.csv")
    df_z14 = pd.read_csv(DATA_DIR / "eda_blindaje_zona14_on_off.csv")

    sub = df_tiros[(df_tiros["era_dt"] == "Era Milito") & (df_tiros["tipo_tiro"] == "Concedido (Rival)")].copy()
    on_row = df_z14[(df_z14["alcance"] == "Era Milito (Ap25-Ap26)") & (df_z14["estado_cancha"].str.contains("ON"))].iloc[0]
    off_row = df_z14[(df_z14["alcance"] == "Era Milito (Ap25-Ap26)") & (df_z14["estado_cancha"].str.contains("OFF"))].iloc[0]

    fig = plt.figure(figsize=(15.4, 7.6), dpi=300)
    gs = gridspec.GridSpec(1, 3, width_ratios=[1.0, 0.56, 1.0], left=0.036, right=0.964, top=0.80, bottom=0.10, wspace=0.06)

    vpitch = VerticalPitch(
        pitch_type="custom",
        pitch_length=105,
        pitch_width=68,
        half=True,
        pitch_color=PITCH_BG,
        line_color=PITCH_LINE,
        linewidth=1.25,
        line_zorder=3,
        corner_arcs=True,
        goal_type="box",
        pad_left=2.0,
        pad_right=2.0,
        pad_bottom=2.5,
        pad_top=4.5,
    )

    panels = [
        (0, 1, "CON OSO EN CANCHA (ON)", f"{on_row['nineties']:.1f} partidos de 90'  ·  {int(on_row['tiros_concedidos'])} tiros", CHIVAS_NAVY, "#476A9E"),
        (2, 0, "SIN OSO EN CANCHA (OFF)", f"{off_row['nineties']:.1f} partidos de 90'  ·  {int(off_row['tiros_concedidos'])} tiros", CHIVAS_RED, CHIVAS_RED),
    ]

    for col_idx, flag, tit, subtit, main_col, dot_col in panels:
        ax = fig.add_subplot(gs[0, col_idx])
        vpitch.draw(ax=ax)

        vpitch.polygon(
            [[(70, 20), (88.5, 20), (88.5, 48), (70, 48)]],
            ax=ax,
            facecolor=CHIVAS_GOLD_SOFT if flag == 1 else CHIVAS_RED_SOFT,
            alpha=0.50,
            edgecolor=CHIVAS_GOLD if flag == 1 else CHIVAS_RED,
            linewidth=1.55,
            linestyle="--",
            zorder=2,
        )
        ax.text(
            21.2,
            71.4,
            "ZONA 14",
            fontsize=8.8,
            fontweight="bold",
            color="#8A6208" if flag == 1 else CHIVAS_RED,
            ha="left",
            va="bottom",
            zorder=4,
        )

        grp = sub[sub["oso_en_cancha_flag"] == flag]
        no_gol = grp[grp["es_gol"] == 0]
        goles = grp[grp["es_gol"] == 1]

        vpitch.scatter(
            no_gol["x"],
            no_gol["y"],
            s=18 + no_gol["xg"] * 500,
            c=dot_col,
            alpha=0.36 if flag == 1 else 0.44,
            edgecolors=BG_WHITE,
            linewidth=0.6,
            zorder=4,
            ax=ax,
        )
        vpitch.scatter(
            goles["x"],
            goles["y"],
            s=40 + goles["xg"] * 320,
            c=CHIVAS_GOLD,
            alpha=0.92,
            edgecolors=INK_PRIMARY,
            linewidth=0.85,
            marker="*",
            zorder=6,
            ax=ax,
        )

        ax.set_title(f"{tit}\n{subtit}", fontfamily=FONT_DISPLAY, fontsize=11.8, color=main_col, pad=8)

    # Panel central: comparativa espejo
    ax_mid = fig.add_subplot(gs[0, 1])
    ax_mid.set_facecolor(BG_WHITE)
    for sp in ax_mid.spines.values():
        sp.set_edgecolor(GRID_LINE)
    ax_mid.set_xticks([])
    ax_mid.set_yticks([])
    ax_mid.set_xlim(-1.08, 1.08)
    ax_mid.set_ylim(-0.6, 5.2)

    glob_on = df_z14[(df_z14["alcance"].str.startswith("Global")) & (df_z14["estado_cancha"].str.contains("ON"))].iloc[0]
    glob_off = df_z14[(df_z14["alcance"].str.startswith("Global")) & (df_z14["estado_cancha"].str.contains("OFF"))].iloc[0]

    metricas = [
        ("Tiros Zona 14 / 90\n(Global Ap24–Ap26)", float(glob_on["tiros_z14_p90"]), float(glob_off["tiros_z14_p90"]), "-16.6%"),
        ("Tiros Zona 14 / 90\n(Era Milito)", float(on_row["tiros_z14_p90"]), float(off_row["tiros_z14_p90"]), "-10.3%"),
        ("xGA Total / 90\n(Era Milito)", float(on_row["xga_p90"]), float(off_row["xga_p90"]), "-7.9%"),
        ("xG Promedio / Tiro\n(Era Milito)", float(on_row["xg_por_tiro"]), float(off_row["xg_por_tiro"]), "-7.5%"),
        ("Tiros Totales / 90\n(Era Milito)", float(on_row["tiros_conc_p90"]), float(off_row["tiros_conc_p90"]), "-0.9%"),
    ]

    ax_mid.text(0, 4.92, "IMPACTO ON vs. OFF", fontfamily=FONT_DISPLAY, fontsize=11.8, color=CHIVAS_NAVY, ha="center", va="center")
    ax_mid.text(-0.55, 4.58, "ON (Marino)", fontsize=8.8, fontweight="bold", color=CHIVAS_NAVY, ha="center")
    ax_mid.text(0.55, 4.58, "OFF (Rojo)", fontsize=8.8, fontweight="bold", color=CHIVAS_RED, ha="center")
    ax_mid.axvline(0, ymin=0.06, ymax=0.86, color=GRID_LINE, linewidth=1.2)

    for idx_m, (label, v_on, v_off, delta_txt) in enumerate(metricas):
        y_pos = 3.9 - idx_m * 0.92
        vmax = max(v_on, v_off)
        w_on = 0.62 * (v_on / vmax)
        w_off = 0.62 * (v_off / vmax)

        ax_mid.barh(y_pos - 0.16, -0.62, height=0.26, color="#F1F5F9", zorder=1)
        ax_mid.barh(y_pos - 0.16, 0.62, height=0.26, color="#F1F5F9", zorder=1)
        ax_mid.barh(y_pos - 0.16, -w_on, height=0.26, color=CHIVAS_NAVY, alpha=0.88, zorder=2)
        ax_mid.barh(y_pos - 0.16, w_off, height=0.26, color=CHIVAS_RED, alpha=0.85, zorder=2)

        fmt = ".3f" if v_on < 0.2 else ".2f"
        ax_mid.text(-w_on - 0.05, y_pos - 0.16, f"{v_on:{fmt}}", fontsize=8.8, fontweight="bold", color=CHIVAS_NAVY, ha="right", va="center")
        ax_mid.text(w_off + 0.05, y_pos - 0.16, f"{v_off:{fmt}}", fontsize=8.8, fontweight="bold", color=CHIVAS_RED, ha="left", va="center")
        ax_mid.text(0, y_pos + 0.19, f"{label}  ({delta_txt})", fontsize=8.5, fontweight="semibold", color=INK_PRIMARY, ha="center", va="center")

    ax_mid.scatter([-0.46], [-0.36], marker="*", s=140, color=CHIVAS_GOLD, edgecolors=INK_PRIMARY, linewidth=0.85)
    ax_mid.text(-0.36, -0.36, "Gol concedido", fontsize=8.3, color=INK_PRIMARY, va="center", ha="left")
    ax_mid.scatter([0.30], [-0.36], marker="o", s=75, color=INK_MUTED, alpha=0.6, edgecolors=INK_PRIMARY, linewidth=0.6)
    ax_mid.text(0.39, -0.36, "Tamaño = xG", fontsize=8.3, color=INK_PRIMARY, va="center", ha="left")

    agregar_marco_y_escudo(
        fig=fig,
        titulo="Blindaje de Zona 14: Disparos Concedidos por Chivas (ON vs. OFF)",
        subtitulo="Era Milito (57 PJ): con el <Oso González en campo>, cae la peligrosidad por disparo (0.098 vs 0.106 xG) y el volumen frontal en <Zona 14>",
        highlight_props=[
            {"color": CHIVAS_NAVY, "fontweight": "bold"},
            {"color": CHIVAS_RED, "fontweight": "bold"},
        ],
        pie_izquierdo="Zona 14: x = 70–88.5 m × y = 20–48 m  |  Minutos reales Era Milito: 3,648' ON vs. 1,482' OFF  |  Fuente: FotMob Shotmaps",
    )

    out = FIGURES_DIR / "02_blindaje_zona14_on_off.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# ===========================================================================
# LAMINA 3: Perfil Percentil PyPizza + Ficha Ejecutiva de Scouting (CDG #28)
# ===========================================================================
def generar_lamina_03_pypizza() -> Path:
    df_radar = pd.read_csv(DATA_DIR / "fact_panel3_radar_11.csv")
    oso_r = df_radar[df_radar["player_id"] == 430764].sort_values("orden_eje")
    med_r = df_radar[df_radar["player_id"] == 0].sort_values("orden_eje")

    params_map = {
        "Entradas / 90": "Entradas/90",
        "Intercepciones / 90": "Intercepciones/90",
        "Acc. Defensivas / 90": "Acciones Def./90",
        "Recuperaciones / 90": "Recuperaciones/90",
        "Pases Precisos / 90": "Pases Precisos/90",
        "% Precisión Pase": "% Precisión Pase",
        "% Pase Largo": "% Pase Largo",
        "Ocasiones Creadas / 90": "Ocasiones/90",
    }

    labels: list[str] = []
    values: list[int] = []
    for _, row in oso_r.iterrows():
        eje = str(row["eje_radar"])
        v_real = float(row["valor_real"])
        pct = int(round(float(row["percentil_0_100"])))
        if "%" in eje:
            labels.append(f"{params_map[eje]}\n({v_real:.1f}%)")
        else:
            labels.append(f"{params_map[eje]}\n({v_real:.2f})")
        values.append(pct)

    slice_colors = [CHIVAS_RED] * 4 + [CHIVAS_NAVY] * 3 + [CHIVAS_GOLD]
    text_colors = [BG_WHITE] * 8

    fig = plt.figure(figsize=(15.2, 8.3), dpi=300)
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.05, 0.95], left=0.05, right=0.96, top=0.77, bottom=0.145, wspace=0.18)

    ax_pizza = fig.add_subplot(gs[0, 0], projection="polar")
    baker = PyPizza(
        params=labels,
        background_color=BG_PAPER,
        straight_line_color=BG_WHITE,
        straight_line_lw=2.0,
        last_circle_color=INK_PRIMARY,
        last_circle_lw=1.3,
        other_circle_color=INK_MUTED,
        other_circle_lw=0.8,
        other_circle_ls="--",
        inner_circle_size=22,
    )
    baker.make_pizza(
        values,
        ax=ax_pizza,
        param_location=113,
        slice_colors=slice_colors,
        value_colors=text_colors,
        value_bck_colors=slice_colors,
        blank_alpha=0.22,
        kwargs_slices=dict(edgecolor=BG_WHITE, zorder=2, linewidth=1.6),
        kwargs_params=dict(color=INK_PRIMARY, fontsize=9.2, fontweight="bold", va="center"),
        kwargs_values=dict(
            color=BG_WHITE,
            fontsize=8.6,
            fontweight="bold",
            zorder=4,
            bbox=dict(edgecolor=BG_WHITE, facecolor=CHIVAS_NAVY, boxstyle="round,pad=0.18", lw=0.8),
        ),
    )

    ax_pizza.text(
        0.5,
        0.5,
        "#28",
        transform=ax_pizza.transAxes,
        fontsize=19,
        fontfamily=FONT_DISPLAY,
        color=CHIVAS_NAVY,
        ha="center",
        va="center",
        zorder=10,
    )

    # Leyenda limpia centrada arriba del PyPizza sin colisionar con ningun texto
    fig.text(0.115, 0.842, "■ Defensa & Contención", fontsize=9.4, fontweight="bold", color=CHIVAS_RED)
    fig.text(0.265, 0.842, "■ Distribución & Control", fontsize=9.4, fontweight="bold", color=CHIVAS_NAVY)
    fig.text(0.415, 0.842, "■ Progresión", fontsize=9.4, fontweight="bold", color="#8A6208")

    # Panel Derecho: Dictamen Tecnico
    ax_card = fig.add_subplot(gs[0, 1])
    ax_card.set_facecolor(BG_WHITE)
    for sp in ax_card.spines.values():
        sp.set_edgecolor(GRID_LINE)
    ax_card.set_xticks([])
    ax_card.set_yticks([])
    ax_card.set_xlim(0, 10)
    ax_card.set_ylim(0, 10)

    ax_card.add_patch(plt.Rectangle((0, 9.05), 10, 0.95, facecolor=CHIVAS_NAVY, edgecolor="none"))
    ax_card.text(0.35, 9.52, "DICTAMEN TÉCNICO · FERNANDO 'OSO' GONZÁLEZ", fontfamily=FONT_DISPLAY, fontsize=11.2, color=BG_WHITE, va="center")

    kpis = [
        ("66.4 / 100", "Índice Ancla (#14 LMX)", CHIVAS_RED),
        ("1.87 PPP", "Con Omar Govea (30 PJ)", CHIVAS_NAVY),
        ("3,648 min", "47 PJ Era Milito (7.03)", "#8A6208"),
    ]
    for i, (val, desc, col) in enumerate(kpis):
        x_box = 0.35 + i * 3.2
        ax_card.add_patch(FancyBboxPatch((x_box, 7.65), 2.95, 1.10, boxstyle="round,pad=0.06,rounding_size=0.14", facecolor=BG_PAPER, edgecolor=GRID_LINE, linewidth=1.0))
        ax_card.text(x_box + 1.475, 8.38, val, fontfamily=FONT_DISPLAY, fontsize=13.5, color=col, ha="center", va="center")
        ax_card.text(x_box + 1.475, 7.88, desc, fontsize=8.0, color=INK_SECONDARY, ha="center", va="center")

    ax_card.text(0.35, 7.18, "MÉTRICA (ERA MILITO)", fontsize=8.3, fontweight="bold", color=INK_SECONDARY)
    ax_card.text(5.45, 7.18, "OSO", fontsize=8.3, fontweight="bold", color=CHIVAS_RED, ha="right")
    ax_card.text(7.25, 7.18, "MED. TOP 50", fontsize=8.3, fontweight="bold", color=CHIVAS_NAVY, ha="right")
    ax_card.text(9.55, 7.18, "PERCENTIL", fontsize=8.3, fontweight="bold", color=INK_PRIMARY, ha="right")
    ax_card.plot([0.35, 9.65], [7.00, 7.00], color=CHIVAS_NAVY, linewidth=1.1)

    for idx_r, (o_row, m_row) in enumerate(zip(oso_r.itertuples(), med_r.itertuples())):
        y = 6.55 - idx_r * 0.56
        if idx_r % 2 == 1:
            ax_card.add_patch(plt.Rectangle((0.25, y - 0.24), 9.5, 0.50, facecolor=BG_PAPER, edgecolor="none"))
        pct = float(o_row.percentil_0_100)
        p_col = CHIVAS_RED if pct < 30 else (CHIVAS_NAVY if pct >= 75 else INK_PRIMARY)
        u = "%" if "%" in o_row.eje_radar else ""
        ax_card.text(0.35, y, o_row.eje_radar, fontsize=8.8, color=INK_PRIMARY, va="center")
        ax_card.text(5.45, y, f"{o_row.valor_real:.2f}" if not u else f"{o_row.valor_real:.1f}%", fontsize=8.9, fontweight="bold", color=CHIVAS_RED, ha="right", va="center")
        ax_card.text(7.25, y, f"{m_row.valor_real:.2f}" if not u else f"{m_row.valor_real:.1f}%", fontsize=8.8, color=INK_SECONDARY, ha="right", va="center")
        ax_card.text(9.55, y, f"P{pct:.1f}", fontsize=8.9, fontweight="bold", color=p_col, ha="right", va="center")

    ax_card.plot([0.35, 9.65], [2.15, 2.15], color=GRID_LINE, linewidth=1.0)
    ax_card.text(0.35, 1.85, "LECTURA DE DIRECCIÓN DEPORTIVA", fontfamily=FONT_DISPLAY, fontsize=9.8, color=CHIVAS_NAVY, va="top")
    ax_card.text(
        0.35,
        1.42,
        "• Ancla élite sin balón y en primer pase corto (P90 en pases precisos/90 y P86 en Tkl/Int).\n"
        "• Brecha marcada en envío largo (47.0% · P7.8) y conducción (0.14 regates/90 · P12.3).\n"
        "• Arquitectura óptima: doble pivote con Omar Govea (#1 LMX en pases precisos/90: 106.5).",
        fontsize=8.5,
        color=INK_PRIMARY,
        linespacing=1.42,
        va="top",
    )

    agregar_marco_y_escudo(
        fig=fig,
        titulo='Perfil Percentil de Fernando "Oso" González (#28) en Liga MX',
        subtitulo="Percentiles 0–100 frente a los <77 mediocentros calificados (min. 900')> de Primera División en la Era Milito (Ap25–Ap26)",
        highlight_props=[{"color": CHIVAS_RED, "fontweight": "bold"}],
        pie_izquierdo="Datos normalizados por 90 minutos reales  |  Contrato vigente hasta 2028-06-30  |  Fuente: FotMob Liga MX",
    )

    out = FIGURES_DIR / "03_perfil_percentil_oso_pypizza.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# ===========================================================================
# LAMINA 4: Benchmarking Liga MX — Cuadrante Individual (N=77) y Duplas (19)
# ===========================================================================
def generar_lamina_04_benchmark() -> Path:
    df_mc = pd.read_csv(DATA_DIR / "agg_ligamx_top_mediocentros.csv")
    df_duplas = pd.read_csv(DATA_DIR / "agg_ligamx_duplas_mediocentros.csv")

    sub_mc = df_mc[df_mc["alcance"] == "Era Milito (Ap25-Ap26)"].copy()
    sub_dp = df_duplas[df_duplas["alcance"] == "Era Milito (Ap25-Ap26)"].copy()

    fig = plt.figure(figsize=(15.6, 7.4), dpi=300)
    gs = gridspec.GridSpec(1, 2, left=0.055, right=0.96, top=0.80, bottom=0.125, wspace=0.22)

    # --- Panel Izquierdo: 77 Mediocentros ---
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG_WHITE)
    ax1.set_xlim(18, 102)
    ax1.set_ylim(20, 96)

    ax1.add_patch(plt.Rectangle((50, 50), 52, 46, facecolor=CHIVAS_GOLD_SOFT, alpha=0.28, edgecolor="none", zorder=0))
    ax1.axhline(50, color=INK_MUTED, linestyle="--", linewidth=1.1, zorder=1)
    ax1.axvline(50, color=INK_MUTED, linestyle="--", linewidth=1.1, zorder=1)
    ax1.grid(True, color=GRID_LINE, linewidth=0.6, alpha=0.7, zorder=0)

    ax1.text(100, 93.5, "ANCLAS ÉLITE\n(Físico + Balón)", fontsize=8.3, fontweight="bold", color="#8A6208", ha="right", va="top")
    ax1.text(20, 93.5, "RECUPERADORES\nPUROS", fontsize=8.0, fontweight="bold", color=CHIVAS_RED, ha="left", va="top")
    ax1.text(100, 22, "ORGANIZADORES /\nREGISTAS", fontsize=8.0, fontweight="bold", color=CHIVAS_NAVY, ha="right", va="bottom")
    ax1.text(20, 22, "INTERIORES", fontsize=8.0, fontweight="semibold", color=INK_MUTED, ha="left", va="bottom")

    destacados_mx = {
        430764: ('Oso González (#14)', CHIVAS_RED, 190),
        610473: ("Omar Govea (#23)", CHIVAS_NAVY, 130),
        921174: ("Luis Romo (#10)", CHIVAS_NAVY, 130),
        1572849: ("César Garza (#2)", "#8A6208", 130),
        950681: ("Marcel Ruíz (#12)", "#8A6208", 120),
        1110661: ("Fidel Ambríz (#18)", CHIVAS_NAVY, 105),
        1239856: ("Salvador Mariscal (#17)", CHIVAS_NAVY, 100),
        971628: ("Érik Lira (#25)", INK_PRIMARY, 100),
        189101: ("J. dos Santos (#1)", INK_PRIMARY, 95),
        1071276: ("Iván Tona (#3)", INK_PRIMARY, 95),
    }

    texts1 = []
    for _, r in sub_mc.iterrows():
        pid = int(r["player_id"])
        x_val = float(r["score_equilibrio_pase"])
        y_val = float(r["score_trabajo_fisico"])
        if pid in destacados_mx:
            lbl, col, sz = destacados_mx[pid]
            ax1.scatter(x_val, y_val, s=sz, c=col, edgecolors=BG_WHITE, linewidth=1.8, zorder=5 if pid != 430764 else 7)
            if pid == 430764:
                ax1.scatter(x_val, y_val, s=sz + 130, facecolors="none", edgecolors=CHIVAS_GOLD, linewidth=2.0, zorder=6)
            texts1.append(ax1.text(x_val, y_val, lbl, fontsize=8.4, fontweight="bold" if col != INK_PRIMARY else "semibold", color=col, zorder=8))
        else:
            sz = max(24, min(95, float(r["minutos_totales"]) / 42.0))
            ax1.scatter(x_val, y_val, s=sz, c=INK_MUTED, alpha=0.38, edgecolors=BG_WHITE, linewidth=0.5, zorder=2)

    adjust_text(
        texts1,
        x=sub_mc["score_equilibrio_pase"].to_numpy(),
        y=sub_mc["score_trabajo_fisico"].to_numpy(),
        ax=ax1,
        expand=(1.55, 1.7),
        arrowprops=dict(arrowstyle="-", color=INK_MUTED, lw=0.75, alpha=0.8),
    )

    ax1.set_title("A. Mediocentros Liga MX (N = 77 · min. 900')", fontfamily=FONT_DISPLAY, fontsize=12.6, color=CHIVAS_NAVY, pad=10)
    ax1.set_xlabel("Equilibrio y Seguridad con Balón (0–100)", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)
    ax1.set_ylabel("Trabajo Físico y Destrucción (0–100)", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)

    # --- Panel Derecho: Dobles Pivotes 19 Clubes ---
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG_WHITE)
    ax2.grid(True, color=GRID_LINE, linewidth=0.6, alpha=0.7, zorder=0)

    med_x = float(sub_dp["pases_precisos_90_dupla"].median())
    med_y = float(sub_dp["tkl_plus_int_90_dupla"].median())
    ax2.axhline(med_y, color=INK_MUTED, linestyle="--", linewidth=1.1, zorder=1)
    ax2.axvline(med_x, color=INK_MUTED, linestyle="--", linewidth=1.1, zorder=1)

    clubes_etiqueta = {
        "Monterrey",
        "Toluca",
        "CF América",
        "Cruz Azul",
        "Tigres",
        "Tijuana",
        "Querétaro FC",
        "Pumas",
        "Puebla",
        "Atlético de San Luis",
    }
    texts2 = []
    for _, r in sub_dp.iterrows():
        club = str(r["club"])
        xv = float(r["pases_precisos_90_dupla"])
        yv = float(r["tkl_plus_int_90_dupla"])
        es_ch = int(r["es_chivas"]) == 1
        if es_ch:
            ax2.scatter(xv, yv, s=220, c=CHIVAS_RED, edgecolors=BG_WHITE, linewidth=2.0, zorder=7)
            ax2.scatter(xv, yv, s=360, facecolors="none", edgecolors=CHIVAS_GOLD, linewidth=2.0, zorder=6)
            # Callout manual con flecha limpia para no tocar el marcador
            ax2.annotate(
                "Chivas (Oso + Govea)\n106.5 pases/90 · #1 LMX",
                xy=(xv, yv + 0.14),
                xytext=(101.0, 7.55),
                fontsize=8.8,
                fontweight="bold",
                color=CHIVAS_RED,
                ha="center",
                bbox=dict(boxstyle="round,pad=0.28", facecolor=BG_WHITE, edgecolor=CHIVAS_RED, linewidth=1.0),
                arrowprops=dict(arrowstyle="-|>", color=CHIVAS_RED, lw=1.1),
                zorder=9,
            )
        else:
            col_c = CHIVAS_NAVY if club in {"Monterrey", "Toluca", "CF América", "Tijuana", "Tigres"} else INK_MUTED
            ax2.scatter(xv, yv, s=95, c=col_c, alpha=0.72 if col_c == CHIVAS_NAVY else 0.55, edgecolors=BG_WHITE, linewidth=1.0, zorder=4)
            if club in clubes_etiqueta:
                texts2.append(ax2.text(xv, yv, club, fontsize=8.2, fontweight="semibold" if col_c == CHIVAS_NAVY else "normal", color=INK_PRIMARY if col_c == CHIVAS_NAVY else INK_SECONDARY, zorder=6))

    ax2.set_xlim(50, 115)
    ax2.set_ylim(3.4, 9.0)
    adjust_text(
        texts2,
        x=sub_dp["pases_precisos_90_dupla"].to_numpy(),
        y=sub_dp["tkl_plus_int_90_dupla"].to_numpy(),
        ax=ax2,
        expand=(1.65, 1.85),
        force_points=(0.5, 0.8),
        arrowprops=dict(arrowstyle="-", color=INK_MUTED, lw=0.75, alpha=0.8),
    )

    ax2.set_title("B. Dobles Pivotes de Liga MX (19 Clubes)", fontfamily=FONT_DISPLAY, fontsize=12.6, color=CHIVAS_NAVY, pad=10)
    ax2.set_xlabel("Pases Precisos / 90 Combinados (Dupla)", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)
    ax2.set_ylabel("Entradas + Intercepciones / 90 (Dupla)", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)

    agregar_marco_y_escudo(
        fig=fig,
        titulo="Benchmarking Liga MX: Posición Individual y Duplas de Mediocentros",
        subtitulo="Era Milito (Ap25–Ap26): <Oso González (#14 LMX)> sostiene el cuadrante élite y junto a <Omar Govea> forma la dupla #1 en pases/90 de la liga",
        highlight_props=[
            {"color": CHIVAS_RED, "fontweight": "bold"},
            {"color": CHIVAS_NAVY, "fontweight": "bold"},
        ],
        pie_izquierdo="Panel A: N=77 mediocentros con mínimo 900' (tamaño = minutos)  |  Panel B: 19 clubes con mediana punteada  |  Fuente: FotMob Liga MX",
    )

    out = FIGURES_DIR / "04_benchmark_ligamx_anclas_y_duplas.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# ===========================================================================
# LAMINA 5: Matriz de Sucesion Ejecutiva — 11 Candidatos Mexicanos vs. Oso
# ===========================================================================
def generar_lamina_05_sucesion() -> Path:
    df_s = pd.read_csv(DATA_DIR / "agg_panel3_shortlist_11.csv")
    oso = df_s[df_s["es_oso"] == 1].iloc[0]
    cands = df_s[df_s["es_oso"] == 0].copy()

    cat_order = {
        "1. Mexicano Sub-23 (Liga MX)": 1,
        "2. Cantera / Expansión Sub-23": 2,
        "3. Mexicano Edad Pico (Liga MX)": 3,
    }
    cands["cat_ord"] = cands["categoria_scouting"].map(cat_order)
    cands = cands.sort_values(["cat_ord", "indice_ancla"], ascending=[False, True]).reset_index(drop=True)

    fig = plt.figure(figsize=(15.6, 8.2), dpi=300)
    gs = gridspec.GridSpec(1, 2, width_ratios=[1.15, 0.98], left=0.215, right=0.96, top=0.775, bottom=0.12, wspace=0.20)

    # --- Panel A: Lollipop de Indice Ancla vs Linea Base del Oso ---
    ax1 = fig.add_subplot(gs[0, 0])
    ax1.set_facecolor(BG_WHITE)
    ax1.grid(axis="x", color=GRID_LINE, linewidth=0.7, alpha=0.8, zorder=0)

    oso_idx = float(oso["indice_ancla"])
    ax1.axvline(oso_idx, color=CHIVAS_RED, linestyle="--", linewidth=1.35, alpha=0.75, zorder=1)
    ax1.text(
        oso_idx + 0.7,
        len(cands) - 0.12,
        f"Referencia Oso: {oso_idx:.1f}",
        fontsize=8.5,
        fontweight="bold",
        color=CHIVAS_RED,
        ha="left",
        va="center",
        bbox=dict(boxstyle="round,pad=0.16", facecolor=BG_WHITE, edgecolor=CHIVAS_RED, linewidth=0.7),
        zorder=6,
    )

    color_map_cat = {
        "1. Mexicano Sub-23 (Liga MX)": CHIVAS_NAVY,
        "2. Cantera / Expansión Sub-23": CHIVAS_RED,
        "3. Mexicano Edad Pico (Liga MX)": "#8A6208",
    }

    y_pos = np.arange(len(cands))
    for i, r in cands.iterrows():
        col = color_map_cat[r["categoria_scouting"]]
        val = float(r["indice_ancla"])
        ax1.hlines(i, 40, val, color=col, linewidth=2.6, alpha=0.82, zorder=3)
        ax1.scatter(val, i, s=115, color=col, edgecolors=BG_WHITE, linewidth=1.6, zorder=5)
        ax1.text(
            val + 1.1,
            i,
            f"{val:.1f}  ({int(r['edad'])}a · {r['pases_cmp_pct']:.1f}%)",
            fontsize=8.3,
            fontweight="semibold",
            color=INK_PRIMARY,
            va="center",
            bbox=dict(facecolor=BG_WHITE, edgecolor="none", pad=0.6, alpha=0.88),
            zorder=6,
        )

    y_labels = [f"{r['jugador']}  [{r['club']}]" for _, r in cands.iterrows()]
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(y_labels, fontsize=8.8, fontweight="semibold", color=INK_PRIMARY)
    ax1.set_xlim(40, 96)
    ax1.set_ylim(-0.7, len(cands) + 0.35)
    ax1.set_xlabel("Índice de Ancla (0–100)", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)
    ax1.set_title("A. Techo de Perfil Ancla por Ruta de Mercado", fontfamily=FONT_DISPLAY, fontsize=12.4, color=CHIVAS_NAVY, pad=10)

    # Leyenda limpia encima de Panel A (fuera del area de datos)
    fig.text(0.215, 0.838, "■ Sub-23 Liga MX", fontsize=9.0, fontweight="bold", color=CHIVAS_NAVY)
    fig.text(0.325, 0.838, "■ Cantera / Expansión MX", fontsize=9.0, fontweight="bold", color=CHIVAS_RED)
    fig.text(0.465, 0.838, "■ Edad Pico Liga MX", fontsize=9.0, fontweight="bold", color="#8A6208")

    # --- Panel B: Similitud Tactica vs Volumen Defensivo ---
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_facecolor(BG_WHITE)
    ax2.grid(True, color=GRID_LINE, linewidth=0.7, alpha=0.8, zorder=0)

    oso_tkl = float(oso["tkl_plus_int_90"])
    ax2.axhline(oso_tkl, color=CHIVAS_RED, linestyle="--", linewidth=1.25, alpha=0.75, zorder=2)
    ax2.text(
        59.8,
        oso_tkl + 0.08,
        f"Oso: {oso_tkl:.2f} Tkl+Int/90",
        fontsize=8.1,
        fontweight="bold",
        color=CHIVAS_RED,
        ha="right",
        va="bottom",
        bbox=dict(facecolor=BG_WHITE, edgecolor="none", pad=0.6, alpha=0.9),
        zorder=4,
    )

    texts2 = []
    for _, r in cands.iterrows():
        col = color_map_cat[r["categoria_scouting"]]
        sx = float(r["similitud_oso_pct"])
        sy = float(r["tkl_plus_int_90"])
        sz = max(70, min(250, float(r["minutos"]) / 16.0))
        ax2.scatter(sx, sy, s=sz, color=col, alpha=0.88, edgecolors=BG_WHITE, linewidth=1.4, zorder=5)
        texts2.append(
            ax2.text(
                sx,
                sy,
                r["jugador"],
                fontsize=8.3,
                fontweight="semibold",
                color=col,
                bbox=dict(facecolor=BG_WHITE, edgecolor="none", pad=0.5, alpha=0.88),
                zorder=7,
            )
        )

    ax2.set_xlim(17, 61.5)
    ax2.set_ylim(1.85, 5.15)
    adjust_text(
        texts2,
        x=cands["similitud_oso_pct"].to_numpy(),
        y=cands["tkl_plus_int_90"].to_numpy(),
        ax=ax2,
        expand=(1.65, 1.9),
        force_points=(0.6, 0.9),
        arrowprops=dict(arrowstyle="-", color=INK_MUTED, lw=0.75, alpha=0.85),
    )

    ax2.set_title("B. Similitud Funcional vs. Desgaste Defensivo", fontfamily=FONT_DISPLAY, fontsize=12.4, color=CHIVAS_NAVY, pad=10)
    ax2.set_xlabel("Similitud Coseno frente al Oso González (%)", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)
    ax2.set_ylabel("Entradas + Intercepciones / 90", fontsize=9.8, fontweight="semibold", color=INK_PRIMARY, labelpad=8)

    agregar_marco_y_escudo(
        fig=fig,
        titulo="Plan de Sucesión Rojiblanco: 11 Candidatos Mexicanos (LMX & Cantera)",
        subtitulo="Cruce entre <Sub-23 Liga MX>, <Cantera / Expansión> y <Edad Pico>: <César Garza> lidera el techo defensivo y <Fidel Ambríz / Mariscal> la clonación táctica",
        highlight_props=[
            {"color": CHIVAS_NAVY, "fontweight": "bold"},
            {"color": CHIVAS_RED, "fontweight": "bold"},
            {"color": "#8A6208", "fontweight": "bold"},
            {"color": CHIVAS_NAVY, "fontweight": "bold"},
            {"color": CHIVAS_RED, "fontweight": "bold"},
        ],
        pie_izquierdo="Base: 77 mediocentros LMX (min. 900') + Cantera/ExpMX  |  Nota: Germán Padilla (Dorados) omite 2 ejes no publicados sin imputación sintética",
    )

    out = FIGURES_DIR / "05_matriz_sucesion_11_relevos.png"
    fig.savefig(out, dpi=300)
    plt.close(fig)
    return out


# ===========================================================================
# PORTADA Y SELLO EDITORIAL PNG (README / GitHub Retina 200 DPI)
# ===========================================================================
def generar_portada_editorial() -> Path:
    """Genera docs/assets/readme_banner.png fiel al manual editorial de Chivas."""
    fig = plt.figure(figsize=(15.0, 4.1), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_xlim(0, 15.0)
    ax.set_ylim(0, 4.1)

    # Lienzo papel editorial + borde sutil
    ax.add_patch(plt.Rectangle((0, 0), 15.0, 4.1, facecolor=BG_PAPER, edgecolor="#CBD5E1", linewidth=1.2))
    # Banda superior institucional marino + filete oro escudo
    ax.add_patch(plt.Rectangle((0, 4.01), 15.0, 0.09, facecolor=CHIVAS_NAVY, edgecolor="none"))
    ax.add_patch(plt.Rectangle((0, 3.985), 15.0, 0.025, facecolor=CHIVAS_GOLD, edgecolor="none"))

    # Lomo izquierdo con 5 franjas verticales rojiblancas
    stripe_w = 0.115
    for i in range(5):
        col = CHIVAS_RED if i % 2 == 0 else BG_WHITE
        ax.add_patch(plt.Rectangle((i * stripe_w, 0.0), stripe_w, 3.985, facecolor=col, edgecolor="none"))

    # Escudo oficial nitido sin aros artificiales
    crest_path = ASSETS_DIR / "chivas_7807.png"
    if crest_path.exists():
        img = Image.open(crest_path).convert("RGBA")
        ab = AnnotationBbox(
            OffsetImage(img, zoom=0.61),
            (1.52, 2.75),
            xycoords="data",
            frameon=False,
            box_alignment=(0.5, 0.5),
            zorder=6,
        )
        ax.add_artist(ab)

    # Jerarquia tipografica central
    ax.text(2.42, 3.30, "El Ancla de Milito", fontfamily=FONT_DISPLAY, fontsize=34, color=CHIVAS_NAVY, ha="left", va="top")
    ax.text(
        2.44,
        2.56,
        'Dossier Técnico #28 · Fernando "Oso" González · Club Deportivo Guadalajara',
        fontsize=13.5,
        fontweight="bold",
        color=CHIVAS_RED,
        ha="left",
        va="top",
    )
    ax.text(
        2.44,
        2.15,
        "Impacto táctico, blindaje de Zona 14 y plan de sucesión en Liga MX (Ap24–Ap26 · corte J17)",
        fontsize=11.0,
        color=INK_SECONDARY,
        ha="left",
        va="top",
    )

    # Media cancha táctica derecha resaltando Zona 14 (mplsoccer.Pitch)
    ax_p = fig.add_axes([0.725, 0.43, 0.245, 0.47])
    p_mini = Pitch(
        pitch_type="custom",
        pitch_length=105,
        pitch_width=68,
        half=True,
        pitch_color=PITCH_BG,
        line_color="#8E9AAB",
        linewidth=1.1,
        corner_arcs=True,
        goal_type="box",
        pad_left=1.5,
        pad_right=2.5,
        pad_bottom=2.0,
        pad_top=2.0,
    )
    p_mini.draw(ax=ax_p)
    p_mini.polygon(
        [[(70, 20), (88.5, 20), (88.5, 48), (70, 48)]],
        ax=ax_p,
        facecolor=CHIVAS_RED,
        alpha=0.14,
        edgecolor=CHIVAS_GOLD,
        linewidth=1.5,
        linestyle="--",
        zorder=4,
    )
    ax_p.text(79.25, 34, "ZONA 14", fontsize=7.4, fontweight="bold", color=CHIVAS_RED, ha="center", va="center", zorder=5)

    # Regla divisoria antes de cinta de metricas
    ax.plot([0.92, 14.52], [1.46, 1.46], color="#CBD5E1", linewidth=1.1)

    # Cinta tipografica inferior con 4 cifras clave separadas por filetes verticales
    metricas = [
        ("92 PJ", "Solo Liga MX (Ap24–Ap26)", CHIVAS_NAVY),
        ("#1 LMX", "Pases/90 · Oso + Govea (106.5)", CHIVAS_RED),
        ("-16.6%", "Tiros concedidos en Zona 14", CHIVAS_NAVY),
        ("11 Perfiles", "Shortlist de relevos MX", "#8A6208"),
    ]
    xs = [0.95, 4.35, 8.05, 11.45]
    for idx_m, ((val, desc, col), x0) in enumerate(zip(metricas, xs)):
        ax.text(x0, 1.08, val, fontfamily=FONT_DISPLAY, fontsize=23, color=col, ha="left", va="center")
        ax.text(x0, 0.56, desc, fontsize=10.2, fontweight="semibold", color=INK_SECONDARY, ha="left", va="center")
        if idx_m < len(metricas) - 1:
            sep_x = xs[idx_m + 1] - 0.34
            ax.plot([sep_x, sep_x], [0.40, 1.24], color=GRID_LINE, linewidth=1.2)

    out = ASSETS_DIR / "readme_banner.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def generar_sello_cierre() -> Path:
    """Genera docs/assets/readme_footer.png acorde al branding editorial Chivas."""
    fig = plt.figure(figsize=(15.0, 1.35), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    ax.set_xlim(0, 15.0)
    ax.set_ylim(0, 1.35)

    ax.add_patch(plt.Rectangle((0, 0), 15.0, 1.35, facecolor=BG_PAPER, edgecolor="#CBD5E1", linewidth=1.2))
    ax.add_patch(plt.Rectangle((0, 1.29), 15.0, 0.06, facecolor=CHIVAS_NAVY, edgecolor="none"))
    ax.add_patch(plt.Rectangle((0, 1.27), 15.0, 0.02, facecolor=CHIVAS_GOLD, edgecolor="none"))

    stripe_w = 0.095
    for i in range(3):
        col = CHIVAS_RED if i % 2 == 0 else BG_WHITE
        ax.add_patch(plt.Rectangle((i * stripe_w, 0.0), stripe_w, 1.27, facecolor=col, edgecolor="none"))

    crest_path = ASSETS_DIR / "chivas_7807.png"
    if crest_path.exists():
        img = Image.open(crest_path).convert("RGBA")
        ab = AnnotationBbox(
            OffsetImage(img, zoom=0.35),
            (0.84, 0.635),
            xycoords="data",
            frameon=False,
            box_alignment=(0.5, 0.5),
            zorder=6,
        )
        ax.add_artist(ab)

    ax.text(1.42, 0.78, "El Ancla de Milito · CDG Inteligencia Deportiva (Dossier #28)", fontfamily=FONT_DISPLAY, fontsize=13.5, color=CHIVAS_NAVY, ha="left", va="center")
    ax.text(1.42, 0.43, 'Fernando "Oso" González (#28) · Liga MX Ap24–Ap26 (92 partidos oficiales)', fontsize=10.5, color=INK_SECONDARY, ha="left", va="center")

    ax.text(14.60, 0.78, "Estudio técnico independiente sin afiliación oficial al C.D. Guadalajara", fontsize=10.5, fontweight="bold", color=CHIVAS_RED, ha="right", va="center")
    ax.text(14.60, 0.43, "Código Python, PowerShell y plantillas propias bajo Licencia MIT · Datos FotMob & ESPN", fontsize=9.8, color=INK_SECONDARY, ha="right", va="center")

    out = ASSETS_DIR / "readme_footer.png"
    fig.savefig(out, dpi=200)
    plt.close(fig)
    return out


def main() -> None:
    configurar_estilo_global()
    salidas = [
        generar_portada_editorial(),
        generar_sello_cierre(),
        generar_lamina_01_ocupacion(),
        generar_lamina_02_zona14(),
        generar_lamina_03_pypizza(),
        generar_lamina_04_benchmark(),
        generar_lamina_05_sucesion(),
    ]
    for ruta in salidas:
        print(f"Generada lamina editorial: {ruta.relative_to(BASE_DIR)} ({ruta.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
