"""
Etapa 4 (Parte C): Generador de canchas limpias calibradas a 105 x 68 m
(sin márgenes exteriores) para usar como Fondo del área de trazado en Power BI Desktop.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parents[1]
ASSETS_DIR = BASE_DIR / "docs" / "assets"

PITCH_W = 105.0
PITCH_H = 68.0
OUT_W, OUT_H = 2100, 1360
SCALE_SS = 2  # Supersampling 2x -> 4200 x 2720 px
PX_PER_M = (OUT_W * SCALE_SS) / PITCH_W  # 40 px/m


THEMES: dict[str, dict[str, Any]] = {
    "clara": {
        "bg_a": (248, 250, 252, 255),
        "bg_b": (241, 245, 249, 255),
        "bg_a_hex": "#F8FAFC",
        "bg_b_hex": "#F1F5F9",
        "line": (0, 32, 91, 185),
        "line_hex": "#00205B",
        "third": (0, 32, 91, 55),
        "third_hex": "#94A3B8",
        "ancla_stroke": (200, 16, 46, 200),
        "ancla_fill": (200, 16, 46, 14),
        "ancla_hex": "#C8102E",
        "z14_stroke": (217, 119, 6, 200),
        "z14_fill": (217, 119, 6, 14),
        "z14_hex": "#D97706",
        "arrow": (0, 32, 91, 170),
        "arrow_hex": "#00205B",
    },
    "navy": {
        "bg_a": (6, 19, 41, 255),
        "bg_b": (11, 27, 59, 255),
        "bg_a_hex": "#061329",
        "bg_b_hex": "#0B1B3B",
        "line": (147, 197, 253, 195),
        "line_hex": "#93C5FD",
        "third": (147, 197, 253, 60),
        "third_hex": "#334155",
        "ancla_stroke": (230, 57, 70, 215),
        "ancla_fill": (230, 57, 70, 22),
        "ancla_hex": "#E63946",
        "z14_stroke": (250, 204, 21, 215),
        "z14_fill": (250, 204, 21, 20),
        "z14_hex": "#FACC15",
        "arrow": (248, 250, 252, 185),
        "arrow_hex": "#F8FAFC",
    },
}


def px(m: float) -> float:
    return m * PX_PER_M


def cargar_fuente(size_px: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidatos = [
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\segoeui.ttf",
    ]
    for ruta in candidatos:
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, size=size_px)
    return ImageFont.load_default()


def dibujar_linea_punteada(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: tuple[int, int, int, int],
    width: int,
    dash_px: float = 28.0,
    gap_px: float = 18.0,
) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dist = math.hypot(x1 - x0, y1 - y0)
    if dist <= 0:
        return
    ux, uy = (x1 - x0) / dist, (y1 - y0) / dist
    pos = 0.0
    while pos < dist:
        end = min(pos + dash_px, dist)
        draw.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * end, y0 + uy * end)], fill=color, width=width)
        pos += dash_px + gap_px


def dibujar_rect_punteado(
    draw_lines: ImageDraw.ImageDraw,
    draw_fill: ImageDraw.ImageDraw,
    x0_m: float,
    y0_m: float,
    x1_m: float,
    y1_m: float,
    stroke: tuple[int, int, int, int],
    fill: tuple[int, int, int, int],
    width: int,
) -> None:
    box = [px(x0_m), px(y0_m), px(x1_m), px(y1_m)]
    draw_fill.rectangle(box, fill=fill)
    dibujar_linea_punteada(draw_lines, (box[0], box[1]), (box[2], box[1]), stroke, width)
    dibujar_linea_punteada(draw_lines, (box[2], box[1]), (box[2], box[3]), stroke, width)
    dibujar_linea_punteada(draw_lines, (box[2], box[3]), (box[0], box[3]), stroke, width)
    dibujar_linea_punteada(draw_lines, (box[0], box[3]), (box[0], box[1]), stroke, width)


def generar_png_cancha(nombre: str, cfg: dict[str, Any]) -> Path:
    w_ss, h_ss = OUT_W * SCALE_SS, OUT_H * SCALE_SS
    img = Image.new("RGBA", (w_ss, h_ss), cfg["bg_a"])
    draw_base = ImageDraw.Draw(img, "RGBA")

    # 6 franjas longitudinales sutiles (cada 17.5 m = 105 / 6)
    band_w = PITCH_W / 6.0
    for i in range(6):
        color = cfg["bg_a"] if i % 2 == 0 else cfg["bg_b"]
        draw_base.rectangle([px(i * band_w), 0, px((i + 1) * band_w), h_ss], fill=color)

    # Capa alfa separada para rellenos semitransparentes reales
    overlay = Image.new("RGBA", (w_ss, h_ss), (0, 0, 0, 0))
    draw_ov = ImageDraw.Draw(overlay, "RGBA")

    # Divisiones suaves por tercios (x = 35 y x = 70 m)
    lw_third = int(px(0.14))
    for tx in (35.0, 70.0):
        dibujar_linea_punteada(draw_ov, (px(tx), 0), (px(tx), h_ss), cfg["third"], width=lw_third, dash_px=24.0, gap_px=20.0)

    img = Image.alpha_composite(img, overlay)
    draw = ImageDraw.Draw(img, "RGBA")

    # Líneas reglamentarias FIFA 105 x 68 m (inset mínimo para quedar visibles dentro del borde)
    lw = int(px(0.22))
    pad = lw / 2.0
    c_line = cfg["line"]
    draw.rectangle([pad, pad, w_ss - pad, h_ss - pad], outline=c_line, width=lw)

    # Línea media y círculo central
    draw.line([(px(52.5), pad), (px(52.5), h_ss - pad)], fill=c_line, width=lw)
    draw.ellipse([px(52.5 - 9.15), px(34.0 - 9.15), px(52.5 + 9.15), px(34.0 + 9.15)], outline=c_line, width=lw)
    r_spot = px(0.45)
    draw.ellipse([px(52.5) - r_spot, px(34.0) - r_spot, px(52.5) + r_spot, px(34.0) + r_spot], fill=c_line)

    # Áreas grande (16.5 x 40.32 m) y chica (5.5 x 18.32 m)
    draw.rectangle([pad, px(13.84), px(16.5), px(54.16)], outline=c_line, width=lw)
    draw.rectangle([pad, px(24.84), px(5.5), px(43.16)], outline=c_line, width=lw)
    draw.rectangle([px(88.5), px(13.84), w_ss - pad, px(54.16)], outline=c_line, width=lw)
    draw.rectangle([px(99.5), px(24.84), w_ss - pad, px(43.16)], outline=c_line, width=lw)

    # Puntos penales (11 m) y arcos de penal (r = 9.15 m)
    draw.ellipse([px(11.0) - r_spot, px(34.0) - r_spot, px(11.0) + r_spot, px(34.0) + r_spot], fill=c_line)
    draw.ellipse([px(94.0) - r_spot, px(34.0) - r_spot, px(94.0) + r_spot, px(34.0) + r_spot], fill=c_line)

    arc_deg = math.degrees(math.acos(5.5 / 9.15))  # ~53.05 deg
    draw.arc(
        [px(11.0 - 9.15), px(34.0 - 9.15), px(11.0 + 9.15), px(34.0 + 9.15)],
        start=-arc_deg,
        end=arc_deg,
        fill=c_line,
        width=lw,
    )
    draw.arc(
        [px(94.0 - 9.15), px(34.0 - 9.15), px(94.0 + 9.15), px(34.0 + 9.15)],
        start=180.0 - arc_deg,
        end=180.0 + arc_deg,
        fill=c_line,
        width=lw,
    )

    # Arcos de esquina (r = 1.0 m)
    rc = px(1.0)
    draw.arc([pad - rc, pad - rc, pad + rc, pad + rc], start=0, end=90, fill=c_line, width=lw)
    draw.arc([w_ss - pad - rc, pad - rc, w_ss - pad + rc, pad + rc], start=90, end=180, fill=c_line, width=lw)
    draw.arc([w_ss - pad - rc, h_ss - pad - rc, w_ss - pad + rc, h_ss - pad + rc], start=180, end=270, fill=c_line, width=lw)
    draw.arc([pad - rc, h_ss - pad - rc, pad + rc, h_ss - pad + rc], start=270, end=360, fill=c_line, width=lw)

    # Dirección de ataque discreta (sin pisar líneas)
    font_atk = cargar_fuente(int(px(1.65)))
    c_arrow = cfg["arrow"]
    label = "ATAQUE CHIVAS"
    bbox = draw.textbbox((0, 0), label, font=font_atk)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    ax_cx = px(82.0)
    ay_cy = px(63.8)
    draw.text((ax_cx - tw / 2 - px(2.6), ay_cy - th / 2 - px(0.3)), label, fill=c_arrow, font=font_atk)
    arr_x0 = ax_cx + tw / 2 - px(1.0)
    arr_x1 = arr_x0 + px(4.8)
    draw.line([(arr_x0, ay_cy), (arr_x1, ay_cy)], fill=c_arrow, width=int(px(0.26)))
    draw.polygon(
        [
            (arr_x1 + px(1.1), ay_cy),
            (arr_x1 - px(0.35), ay_cy - px(0.85)),
            (arr_x1 - px(0.35), ay_cy + px(0.85)),
        ],
        fill=c_arrow,
    )

    out_path = ASSETS_DIR / f"cancha_chivas_{nombre}.png"
    img_final = img.resize((OUT_W, OUT_H), Image.Resampling.LANCZOS).convert("RGB")
    img_final.save(out_path, format="PNG", optimize=True)
    return out_path


def generar_svg_cancha(nombre: str, cfg: dict[str, Any]) -> Path:
    band_w = PITCH_W / 6.0
    arc_deg = math.acos(5.5 / 9.15)
    dx = 9.15 * math.cos(arc_deg)
    dy = 9.15 * math.sin(arc_deg)
    # Arco izquierdo desde (16.5, 34-dy) a (16.5, 34+dy)
    la_x = 11.0 + dx
    la_y0, la_y1 = 34.0 - dy, 34.0 + dy
    ra_x = 94.0 - dx

    stripes = "\n".join(
        f'  <rect x="{i * band_w:.3f}" y="0" width="{band_w:.3f}" height="68" fill="{cfg["bg_a_hex"] if i % 2 == 0 else cfg["bg_b_hex"]}"/>'
        for i in range(6)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 105 68" width="2100" height="1360" font-family="Segoe UI, Arial, sans-serif">
{stripes}
  <line x1="35" y1="0" x2="35" y2="68" stroke="{cfg['third_hex']}" stroke-width="0.16" stroke-dasharray="0.8,0.6" stroke-opacity="0.45"/>
  <line x1="70" y1="0" x2="70" y2="68" stroke="{cfg['third_hex']}" stroke-width="0.16" stroke-dasharray="0.8,0.6" stroke-opacity="0.45"/>
  <g fill="none" stroke="{cfg['line_hex']}" stroke-width="0.22" stroke-opacity="0.75">
    <rect x="0.11" y="0.11" width="104.78" height="67.78"/>
    <line x1="52.5" y1="0.11" x2="52.5" y2="67.89"/>
    <circle cx="52.5" cy="34" r="9.15"/>
    <rect x="0.11" y="13.84" width="16.39" height="40.32"/>
    <rect x="0.11" y="24.84" width="5.39" height="18.32"/>
    <rect x="88.5" y="13.84" width="16.39" height="40.32"/>
    <rect x="99.5" y="24.84" width="5.39" height="18.32"/>
    <path d="M {la_x:.2f} {la_y0:.2f} A 9.15 9.15 0 0 1 {la_x:.2f} {la_y1:.2f}"/>
    <path d="M {ra_x:.2f} {la_y0:.2f} A 9.15 9.15 0 0 0 {ra_x:.2f} {la_y1:.2f}"/>
    <path d="M 1.11 0.11 A 1 1 0 0 1 0.11 1.11"/>
    <path d="M 104.89 1.11 A 1 1 0 0 1 103.89 0.11"/>
    <path d="M 103.89 67.89 A 1 1 0 0 1 104.89 66.89"/>
    <path d="M 0.11 66.89 A 1 1 0 0 1 1.11 67.89"/>
  </g>
  <circle cx="52.5" cy="34" r="0.4" fill="{cfg['line_hex']}" fill-opacity="0.75"/>
  <circle cx="11" cy="34" r="0.35" fill="{cfg['line_hex']}" fill-opacity="0.75"/>
  <circle cx="94" cy="34" r="0.35" fill="{cfg['line_hex']}" fill-opacity="0.75"/>
  <text x="81" y="64.6" fill="{cfg['arrow_hex']}" fill-opacity="0.75" font-size="1.7" font-weight="bold" text-anchor="middle">ATAQUE CHIVAS &#x2794;</text>
</svg>
"""
    out_path = ASSETS_DIR / f"cancha_chivas_{nombre}.svg"
    out_path.write_text(svg, encoding="utf-8")
    return out_path


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    for nombre, cfg in THEMES.items():
        png_p = generar_png_cancha(nombre, cfg)
        svg_p = generar_svg_cancha(nombre, cfg)
        print(f"Generado {nombre}: {png_p.name} ({png_p.stat().st_size} bytes) | {svg_p.name}")


if __name__ == "__main__":
    main()
