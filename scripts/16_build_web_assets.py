"""
Stage 02 (`02_assets`): Descarga/normaliza los 21 escudos locales (19 Liga MX + 2 Expansión MX),
los 2 medallones HD de Power BI y los 12 retratos transparentes de candidatos.

Usa librería estándar de Python + System.Drawing (.NET en Windows) para redimensionado RGBA PNG.
"""

from __future__ import annotations

import json
import shutil
import struct
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[1]
DOCS_ASSETS = BASE_DIR / "docs" / "assets"
CANDIDATOS_DIR = DOCS_ASSETS / "candidatos"
PBI_REG_DIR = BASE_DIR / "powerbi" / "oso_milito_report.Report" / "StaticResources" / "RegisteredResources"

WEB_DIR = BASE_DIR / "web"
ASSETS_DIR = WEB_DIR / "assets"
CLUBS_DIR = ASSETS_DIR / "clubs"
PLAYERS_DIR = ASSETS_DIR / "players"
STAGE_OUT_DIR = WEB_DIR / "stages" / "02_assets" / "output"
WEB_DATA_DIR = WEB_DIR / "data"

CLUBS: dict[str, str] = {
    "7807": "Chivas",
    "7849": "Monterrey",
    "6618": "Toluca",
    "6576": "CF América",
    "6578": "Cruz Azul",
    "8561": "Tigres",
    "1946": "Pumas",
    "7857": "Santos Laguna",
    "6577": "Atlas",
    "7847": "Puebla",
    "1841": "León",
    "7848": "Pachuca",
    "1842": "Necaxa",
    "1943": "Querétaro FC",
    "6358": "Atlético de San Luis",
    "162418": "Tijuana",
    "649424": "FC Juárez",
    "1170234": "Mazatlán FC",
    "1942": "Atlante",
    "162404": "CD Tapatío",
    "2034": "Dorados de Sinaloa",
}

MEDALLONES: dict[str, Path] = {
    "oso_panel1.png": PBI_REG_DIR / "Gemini_Generated_Image_om6mkro9852922952398351.png",
    "oso_govea_panel2.png": PBI_REG_DIR / "Gemini_Generated_Image_3bmilf318578036077998683.png",
}

PNG_SIG = b"\x89PNG\r\n\x1a\n"


def is_valid_png(path: Path) -> tuple[bool, int, int, int]:
    if not path.exists():
        return False, 0, 0, 0
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != PNG_SIG:
        return False, len(data), 0, 0
    w, h = struct.unpack(">II", data[16:24])
    return True, len(data), w, h


def resize_png_dotnet(src: Path, dst: Path, max_dim: int) -> None:
    src_s = str(src).replace("'", "''")
    dst_s = str(dst).replace("'", "''")
    ps_script = f"""
Add-Type -AssemblyName System.Drawing
$img = [System.Drawing.Image]::FromFile('{src_s}')
try {{
    $scale = [Math]::Min($maxDim / $img.Width, $maxDim / $img.Height)
    $w = [Math]::Max(1, [int][Math]::Round($img.Width * $scale))
    $h = [Math]::Max(1, [int][Math]::Round($img.Height * $scale))
    $bmp = New-Object System.Drawing.Bitmap($w, $h, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    try {{
        $g = [System.Drawing.Graphics]::FromImage($bmp)
        $g.Clear([System.Drawing.Color]::Transparent)
        $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
        $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::HighQuality
        $g.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
        $g.CompositingQuality = [System.Drawing.Drawing2D.CompositingQuality]::HighQuality
        $g.DrawImage($img, 0, 0, $w, $h)
        $g.Dispose()
        $bmp.Save('{dst_s}', [System.Drawing.Imaging.ImageFormat]::Png)
    }} finally {{
        $bmp.Dispose()
    }}
}} finally {{
    $img.Dispose()
}}
""".replace("$maxDim", str(max_dim))
    res = subprocess.run(
        ["powershell", "-NoProfile", "-Command", ps_script],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"Error redimensionando {src.name}: {res.stderr.strip()}")


def download_crest(team_id: str, dst: Path) -> None:
    url = f"https://images.fotmob.com/image_resources/logo/teamlogo/{team_id}.png"
    last_exc: Exception | None = None
    for attempt in range(1, 5):
        try:
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
                    "Accept": "image/avif,image/webp,image/png,image/*;q=0.9,*/*;q=0.8",
                    "Referer": "https://www.fotmob.com/",
                    "Connection": "close",
                },
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = resp.read()
            if data[:8] != PNG_SIG:
                raise ValueError(f"Respuesta no PNG para club {team_id} desde {url}")
            tmp = dst.with_suffix(".raw.png")
            tmp.write_bytes(data)
            resize_png_dotnet(tmp, dst, 96)
            tmp.unlink(missing_ok=True)
            time.sleep(0.3)
            return
        except Exception as exc:
            last_exc = exc
            time.sleep(0.9 * attempt)
    if last_exc:
        raise last_exc


def main() -> None:
    CLUBS_DIR.mkdir(parents=True, exist_ok=True)
    PLAYERS_DIR.mkdir(parents=True, exist_ok=True)
    STAGE_OUT_DIR.mkdir(parents=True, exist_ok=True)
    WEB_DATA_DIR.mkdir(parents=True, exist_ok=True)

    errors: list[str] = []
    manifest: dict[str, Any] = {
        "clubs": {},
        "medallones": {},
        "players": {},
        "favicon": "assets/favicon.png",
    }

    # 1. Clubes
    chivas_src = DOCS_ASSETS / "chivas_7807.png"
    resize_png_dotnet(chivas_src, CLUBS_DIR / "7807.png", 96)
    resize_png_dotnet(chivas_src, ASSETS_DIR / "favicon.png", 64)

    for tid, name in CLUBS.items():
        dst = CLUBS_DIR / f"{tid}.png"
        ok, size_b, w, h = is_valid_png(dst)
        if tid != "7807" and not ok:
            try:
                download_crest(tid, dst)
            except Exception as exc:
                errors.append(f"Club {name} ({tid}): {exc}")
                continue
        ok, size_b, w, h = is_valid_png(dst)
        if not ok or size_b == 0:
            errors.append(f"Club PNG inválido {dst.name}")
        else:
            manifest["clubs"][tid] = {
                "name": name,
                "path": f"assets/clubs/{tid}.png",
                "width": w,
                "height": h,
                "kb": round(size_b / 1024.0, 1),
            }

    # 2. Medallones HD Panel 1 & Panel 2
    for key, src in MEDALLONES.items():
        dst = PLAYERS_DIR / key
        if not src.exists():
            errors.append(f"No existe medallón fuente {src}")
            continue
        for dim in (280, 240, 200):
            resize_png_dotnet(src, dst, dim)
            if dst.stat().st_size <= 150 * 1024:
                break
        ok, size_b, w, h = is_valid_png(dst)
        if not ok or size_b > 150 * 1024:
            errors.append(f"Medallón {key} excede 150 KB o inválido ({size_b} B)")
        else:
            manifest["medallones"][key] = {
                "path": f"assets/players/{key}",
                "width": w,
                "height": h,
                "kb": round(size_b / 1024.0, 1),
            }

    # 3. Candidatos y Chivas Default (12 PNGs)
    cand_pngs = sorted(CANDIDATOS_DIR.glob("*.png"))
    if len(cand_pngs) < 12:
        errors.append(f"Se esperaban 12 PNGs en candidatos/, hay {len(cand_pngs)}")
    for src in cand_pngs:
        dst = PLAYERS_DIR / src.name
        for dim in (280, 240, 200):
            resize_png_dotnet(src, dst, dim)
            if dst.stat().st_size <= 150 * 1024:
                break
        ok, size_b, w, h = is_valid_png(dst)
        if not ok or size_b > 150 * 1024:
            errors.append(f"Retrato {src.name} excede 150 KB o inválido ({size_b} B)")
        else:
            pid = src.name.split("_", 1)[0]
            manifest["players"][pid] = {
                "filename": src.name,
                "path": f"assets/players/{src.name}",
                "width": w,
                "height": h,
                "kb": round(size_b / 1024.0, 1),
            }

    manifest_json = json.dumps(manifest, ensure_ascii=False, indent=2)
    (STAGE_OUT_DIR / "assets_manifest.json").write_text(manifest_json, encoding="utf-8")
    (WEB_DATA_DIR / "assets_manifest.js").write_text(
        f"window.OSO_ASSETS_MANIFEST = {manifest_json};\n", encoding="utf-8"
    )

    if errors:
        check_text = "fail: " + "; ".join(errors) + "\n"
        (STAGE_OUT_DIR / "check.md").write_text(check_text, encoding="utf-8")
        print(check_text)
        raise SystemExit(1)

    check_text = (
        f"pass — {len(manifest['clubs'])} escudos locales, "
        f"{len(manifest['medallones'])} medallones HD y "
        f"{len(manifest['players'])} retratos transparentes optimizados (<= 150 KB).\n"
    )
    (STAGE_OUT_DIR / "check.md").write_text(check_text, encoding="utf-8")
    print(check_text.strip())


if __name__ == "__main__":
    main()
