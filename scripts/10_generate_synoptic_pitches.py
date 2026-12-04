"""
Etapa 4 (Parte D): Agrega `zona_termica_54` (9x6) y `zona_synoptic_15` (5x3,
máximo gratuito de OKViz Synoptic Panel) a `fact_mediocentros_heatmap_coords.csv`,
y genera:
  - SVG para OKViz Synoptic Panel (15, 18 y 54 zonas)
  - TopoJSONs calibrados para el visual nativo Mapa de Formas (Shape Map) de Power BI
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
PROCESSED_CSV = BASE_DIR / "data" / "processed" / "fact_mediocentros_heatmap_coords.csv"
PBI_CSV = BASE_DIR / "powerbi" / "csv_para_powerbi" / "fact_mediocentros_heatmap_coords.csv"
ASSETS_DIR = BASE_DIR / "docs" / "assets"

PITCH_W = 105.0
PITCH_H = 68.0


def calcular_zona_54(x: float, y: float) -> str:
    col_x = min(9, max(1, int(float(x) // (PITCH_W / 9.0)) + 1))
    row_y = min(6, max(1, int(float(y) // (PITCH_H / 6.0)) + 1))
    return f"H{col_x}_{row_y}"


def calcular_zona_15(x: float, y: float) -> str:
    col_x = min(5, max(1, int(float(x) // 21.0) + 1))
    if float(y) < 22.67:
        row_y = 1
    elif float(y) <= 45.33:
        row_y = 2
    else:
        row_y = 3
    return f"S{col_x}_{row_y}"


def actualizar_csv_zonas() -> tuple[int, int, int]:
    df = pd.read_csv(PROCESSED_CSV)
    df["zona_termica_54"] = [calcular_zona_54(x, y) for x, y in zip(df["x"], df["y"])]
    df["zona_synoptic_15"] = [calcular_zona_15(x, y) for x, y in zip(df["x"], df["y"])]
    df.to_csv(PROCESSED_CSV, index=False, encoding="utf-8-sig")
    if PBI_CSV.parent.exists():
        df.to_csv(PBI_CSV, index=False, encoding="utf-8-sig")
    return len(df), df["zona_termica_54"].nunique(), df["zona_synoptic_15"].nunique()


def grupo_lineas_fifa_svg() -> str:
    arc_deg = math.acos(5.5 / 9.15)
    dx = 9.15 * math.cos(arc_deg)
    dy = 9.15 * math.sin(arc_deg)
    la_x = 11.0 + dx
    la_y0, la_y1 = 34.0 - dy, 34.0 + dy
    ra_x = 94.0 - dx

    return f"""  <g data-okviz-area-type="decoration" data-okviz-unbound="true" pointer-events="none">
    <g fill="none" stroke="#00205B" stroke-width="0.28" stroke-opacity="0.88">
      <rect x="0.14" y="0.14" width="104.72" height="67.72"/>
      <line x1="52.5" y1="0.14" x2="52.5" y2="67.86"/>
      <circle cx="52.5" cy="34" r="9.15"/>
      <rect x="0.14" y="13.84" width="16.36" height="40.32"/>
      <rect x="0.14" y="24.84" width="5.36" height="18.32"/>
      <rect x="88.5" y="13.84" width="16.36" height="40.32"/>
      <rect x="99.5" y="24.84" width="5.36" height="18.32"/>
      <path d="M {la_x:.2f} {la_y0:.2f} A 9.15 9.15 0 0 1 {la_x:.2f} {la_y1:.2f}"/>
      <path d="M {ra_x:.2f} {la_y0:.2f} A 9.15 9.15 0 0 0 {ra_x:.2f} {la_y1:.2f}"/>
      <path d="M 1.14 0.14 A 1 1 0 0 1 0.14 1.14"/>
      <path d="M 104.86 1.14 A 1 1 0 0 1 103.86 0.14"/>
      <path d="M 103.86 67.86 A 1 1 0 0 1 104.86 66.86"/>
      <path d="M 0.14 66.86 A 1 1 0 0 1 1.14 67.86"/>
    </g>
    <circle cx="52.5" cy="34" r="0.42" fill="#00205B" fill-opacity="0.88"/>
    <circle cx="11" cy="34" r="0.38" fill="#00205B" fill-opacity="0.88"/>
    <circle cx="94" cy="34" r="0.38" fill="#00205B" fill-opacity="0.88"/>
    <text x="81" y="64.6" fill="#00205B" fill-opacity="0.82" font-family="Segoe UI, Arial, sans-serif" font-size="1.75" font-weight="bold" text-anchor="middle">ATAQUE CHIVAS &#x2794;</text>
  </g>"""


def escribir_svg_zonas(nombre_archivo: str, rects: list[str]) -> Path:
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 105 68" width="1050" height="680">
  <g>
{chr(10).join(rects)}
  </g>
{grupo_lineas_fifa_svg()}
</svg>
"""
    out = ASSETS_DIR / nombre_archivo
    out.write_text(svg, encoding="utf-8")
    return out


def construir_zonas_grid(ncols: int, prefix: str, filas_y: list[tuple[int, float, float]]) -> list[tuple[str, float, float, float, float]]:
    band_w = PITCH_W / ncols
    zonas: list[tuple[str, float, float, float, float]] = []
    for col_x in range(1, ncols + 1):
        x0 = (col_x - 1) * band_w
        for row_y, y0, h in filas_y:
            zonas.append((f"{prefix}{col_x}_{row_y}", x0, y0, band_w, h))
    return zonas


def generar_topojson(nombre_archivo: str, zonas: list[tuple[str, float, float, float, float]]) -> Path:
    """
    Genera un archivo TopoJSON v1 calibrado para Shape Map de Power BI.
    Centra las coordenadas cerca del ecuador [-5.25..5.25] x [-3.4..3.4]
    invirtiendo Y para que Carril Izquierdo (y=0..22.67) quede arriba.
    """
    geometries: list[dict[str, Any]] = []
    arcs: list[list[list[float]]] = []
    scale = 0.1

    for idx, (zid, x0, y0, w, h) in enumerate(zonas):
        lon0 = round((x0 - 52.5) * scale, 5)
        lon1 = round((x0 + w - 52.5) * scale, 5)
        # Invertir Y: latitud mayor arriba
        lat_top = round((34.0 - y0) * scale, 5)
        lat_bot = round((34.0 - (y0 + h)) * scale, 5)
        ring = [
            [lon0, lat_bot],
            [lon1, lat_bot],
            [lon1, lat_top],
            [lon0, lat_top],
            [lon0, lat_bot],
        ]
        arcs.append(ring)
        geometries.append(
            {
                "type": "Polygon",
                "id": zid,
                "properties": {"name": zid},
                "arcs": [[idx]],
            }
        )

    topo = {
        "type": "Topology",
        "objects": {
            "cancha": {
                "type": "GeometryCollection",
                "geometries": geometries,
            }
        },
        "arcs": arcs,
    }
    out = ASSETS_DIR / nombre_archivo
    out.write_text(json.dumps(topo, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return out


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    total_rows, n54, n15 = actualizar_csv_zonas()

    filas_3 = [(1, 0.0, 22.67), (2, 22.67, 22.66), (3, 45.33, 22.67)]
    dy_6 = PITCH_H / 6.0
    filas_6 = [(r, (r - 1) * dy_6, dy_6) for r in range(1, 7)]

    z15 = construir_zonas_grid(5, "S", filas_3)
    z18 = construir_zonas_grid(6, "Z", filas_3)
    z54 = construir_zonas_grid(9, "H", filas_6)

    p15 = escribir_svg_zonas(
        "cancha_synoptic_15_zonas_free.svg",
        [f'    <rect id="{zid}" x="{x0:.3f}" y="{y0:.2f}" width="{w:.3f}" height="{h:.2f}" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.14"/>' for zid, x0, y0, w, h in z15],
    )
    p18 = escribir_svg_zonas(
        "cancha_synoptic_18_zonas.svg",
        [f'    <rect id="{zid}" x="{x0:.3f}" y="{y0:.2f}" width="{w:.3f}" height="{h:.2f}" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="0.14"/>' for zid, x0, y0, w, h in z18],
    )
    p54 = escribir_svg_zonas(
        "cancha_synoptic_54_termica.svg",
        [f'    <rect id="{zid}" x="{x0:.3f}" y="{y0:.3f}" width="{w:.3f}" height="{h:.3f}" fill="#F8FAFC" stroke="#E2E8F0" stroke-width="0.08"/>' for zid, x0, y0, w, h in z54],
    )

    t18 = generar_topojson("cancha_shapemap_18_zonas.json", z18)
    t54 = generar_topojson("cancha_shapemap_54_termica.json", z54)

    print(f"CSV actualizado: {total_rows} filas | zonas_54={n54} | zonas_15={n15}")
    print(f"SVGs: {p15.name}, {p18.name}, {p54.name}")
    print(f"TopoJSONs: {t18.name}, {t54.name}")


if __name__ == "__main__":
    main()
