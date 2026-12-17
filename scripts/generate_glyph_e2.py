#!/usr/bin/env python3
"""
Generate bedrock/font/glyph_E2.png from the Java font definitions in
java/assets/minecraft/font/default.json.

The Bedrock glyph page is a 2560x2560 RGBA atlas (GRID * CELL) divided into a
16x16 grid. Each 160x160 cell corresponds to Unicode character U+E2XX where
  col = XX & 0x0F  (lower nibble)
  row = XX >> 4    (upper nibble)

Each glyph is cropped from its Java bitmap, trimmed, scaled (nearest neighbour,
at most MAX_UPSCALE times upscaled, never larger than a cell) and centered in
its cell.

With --variant mobile the rank glyphs (endernation:font/tags/ranks/) are drawn
MOBILE_RANK_SCALE times as large, keeping their left edge, and the atlas goes to
bedrock-mobile/font/glyph_E2.png (pack for touch devices, see docs/STRUCTURE.md).

Uses ImageMagick 7 (magick) for all image operations. Exits with status 1 and a
message on stderr if magick is missing, a command fails or a source texture is
missing.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from typing import Optional

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_JSON = os.path.join(REPO_ROOT, "java/assets/minecraft/font/default.json")
OUTPUTS = {
    "default": os.path.join(REPO_ROOT, "bedrock/font/glyph_E2.png"),
    "mobile": os.path.join(REPO_ROOT, "bedrock-mobile/font/glyph_E2.png"),
}
JAVA_ASSETS = os.path.join(REPO_ROOT, "java/assets")

GLYPH_BASE = 0xE200
GLYPH_COUNT = 0x100
CELL = 160
GRID = 16
IMG_SIZE = CELL * GRID
MAX_UPSCALE = 2.0
MIN_SCALABLE_DIMENSION = 2
PNG_RGBA = ["-type", "TrueColorAlpha", "-define", "png:color-type=6"]
# Rank glyphs (scoreboard and chat prefixes) are too large on phones and tablets; the mobile variant shrinks them.
RANK_GLYPHS_PREFIX = "endernation:font/tags/ranks/"
MOBILE_RANK_SCALE = 0.5


class GlyphError(Exception):
    """A fatal problem that is reported without a traceback."""


def resolve_java_texture(file_ref: str) -> Optional[str]:
    """Resolve a 'namespace:path' font file reference to an absolute path."""
    ns, rel = file_ref.split(":", 1)
    path = os.path.join(JAVA_ASSETS, ns, "textures", rel)
    return path if os.path.exists(path) else None


def require_magick() -> None:
    if shutil.which("magick") is None:
        raise GlyphError(
            "ImageMagick 7 ('magick') not found in PATH. "
            "Install it, e.g. 'sudo pacman -S imagemagick' or 'apt install imagemagick'."
        )


def magick(*args: str) -> str:
    """Run magick and return stdout; raise GlyphError with stderr on failure."""
    result = subprocess.run(["magick", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise GlyphError(f"magick {' '.join(args[:4])} ... failed: {result.stderr.strip()}")
    return result.stdout


def parse_dimensions(output: str) -> tuple[int, int]:
    width, height = output.strip().split("x")
    return int(width), int(height)


def get_image_dimensions(path: str) -> tuple[int, int]:
    return parse_dimensions(magick("identify", "-format", "%wx%h", path))


def get_trimmed_dimensions(src_path: str, crop: tuple[int, int, int, int]) -> tuple[int, int]:
    cell_w, cell_h, crop_x, crop_y = crop
    return parse_dimensions(magick(
        src_path,
        "-crop", f"{cell_w}x{cell_h}+{crop_x}+{crop_y}",
        "+repage",
        "-trim",
        "+repage",
        "-format", "%wx%h",
        "info:",
    ))


def get_target_dimensions(trimmed_w: int, trimmed_h: int) -> tuple[int, int]:
    if trimmed_w <= MIN_SCALABLE_DIMENSION and trimmed_h <= MIN_SCALABLE_DIMENSION:
        return trimmed_w, trimmed_h

    scale = min(CELL / trimmed_w, CELL / trimmed_h)
    if scale > 1:
        scale = min(scale, MAX_UPSCALE)

    target_w = max(1, round(trimmed_w * scale))
    target_h = max(1, round(trimmed_h * scale))
    return target_w, target_h


def collect_e2_glyphs(font_data: dict) -> dict[int, dict]:
    glyphs: dict[int, dict] = {}
    for provider in font_data["providers"]:
        if provider["type"] != "bitmap":
            continue
        chars = provider["chars"]
        file_ref = provider["file"]
        total_rows = len(chars)
        total_cols = max(len(row) for row in chars) if chars else 1
        for row_idx, row_str in enumerate(chars):
            for col_idx, ch in enumerate(row_str):
                code = ord(ch)
                if GLYPH_BASE <= code < GLYPH_BASE + GLYPH_COUNT:
                    glyphs[code - GLYPH_BASE] = {
                        "file_ref":   file_ref,
                        "img_row":    row_idx,
                        "img_col":    col_idx,
                        "total_rows": total_rows,
                        "total_cols": total_cols,
                    }
    return glyphs


def create_blank_canvas(path: str) -> None:
    magick("-size", f"{IMG_SIZE}x{IMG_SIZE}", "xc:none",
           *PNG_RGBA, path)


def composite_glyph(canvas: str, src_path: str, crop: tuple[int, int, int, int],
                    dest: tuple[int, int], output: str, scale: float = 1.0) -> None:
    cell_w, cell_h, crop_x, crop_y = crop
    dest_x, dest_y = dest
    trimmed_w, trimmed_h = get_trimmed_dimensions(src_path, crop)
    full_w, full_h = get_target_dimensions(trimmed_w, trimmed_h)
    target_w = max(1, round(full_w * scale))
    target_h = max(1, round(full_h * scale))
    # A smaller glyph keeps the left edge of the full one, so no gap opens before it.
    offset_x = dest_x + max(0, (CELL - full_w) // 2)
    offset_y = dest_y + max(0, (CELL - target_h) // 2)
    magick(
        canvas,
        "(",
            src_path,
            "-crop", f"{cell_w}x{cell_h}+{crop_x}+{crop_y}",
            "+repage",
            "-trim", "+repage",
            "-filter", "Point",
            "-resize", f"{target_w}x{target_h}!",
            "-background", "none",
        ")",
        "-gravity", "NorthWest",
        "-geometry", f"+{offset_x}+{offset_y}",
        "-composite",
        *PNG_RGBA,
        output,
    )


def parse_variant() -> str:
    parser = argparse.ArgumentParser(description="Generate the Bedrock glyph page U+E2xx.")
    parser.add_argument("--variant", choices=sorted(OUTPUTS), default="default",
                        help="mobile: smaller rank glyphs for touch devices")
    return parser.parse_args().variant


def glyph_scale(variant: str, file_ref: str) -> float:
    if variant == "mobile" and file_ref.startswith(RANK_GLYPHS_PREFIX):
        return MOBILE_RANK_SCALE
    return 1.0


def main() -> None:
    variant = parse_variant()
    output = OUTPUTS[variant]
    require_magick()
    with open(FONT_JSON, encoding="utf-8") as f:
        font_data = json.load(f)

    glyphs = collect_e2_glyphs(font_data)
    print(f"Found {len(glyphs)} E2xx glyphs defined in default.json")

    with tempfile.TemporaryDirectory() as tmpdir:
        canvas = os.path.join(tmpdir, "canvas.png")
        create_blank_canvas(canvas)

        for xx in sorted(glyphs):
            info = glyphs[xx]
            src_path = resolve_java_texture(info["file_ref"])
            if src_path is None:
                raise GlyphError(f"U+E2{xx:02X}: source texture not found: {info['file_ref']}")

            src_w, src_h = get_image_dimensions(src_path)
            cell_w = src_w // info["total_cols"]
            cell_h = src_h // info["total_rows"]
            crop_x = info["img_col"] * cell_w
            crop_y = info["img_row"] * cell_h

            dest_col, dest_row = xx % GRID, xx // GRID
            dest_x, dest_y = dest_col * CELL, dest_row * CELL

            next_canvas = os.path.join(tmpdir, f"step_{xx:02X}.png")
            composite_glyph(
                canvas, src_path,
                (cell_w, cell_h, crop_x, crop_y),
                (dest_x, dest_y),
                next_canvas,
                glyph_scale(variant, info["file_ref"]),
            )
            canvas = next_canvas
            print(f"  U+E2{xx:02X} -> cell ({dest_col},{dest_row}) from {os.path.basename(src_path)} row={info['img_row']} col={info['img_col']}")

        os.makedirs(os.path.dirname(output), exist_ok=True)
        shutil.copy2(canvas, output)

    print(f"\nDone! Written to {output}")


if __name__ == "__main__":
    try:
        main()
    except GlyphError as error:
        print(f"[ERROR] {error}", file=sys.stderr)
        sys.exit(1)
