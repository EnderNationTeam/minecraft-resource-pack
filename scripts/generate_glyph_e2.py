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

Text-line glyphs (Java "height" up to TEXT_LINE_HEIGHT: rank images, scoreboard
headings) get the size they have on Java instead: Bedrock shows a glyph page at a
fixed pixel density (a bigger atlas means bigger glyphs), about
ATLAS_PX_PER_GUI_PX atlas pixels per GUI pixel, so the glyph is scaled to
Java height * ATLAS_PX_PER_GUI_PX for its source cell height. Glyphs from a font
folder in BEDROCK_SCALE_BY_DIR (rank glyphs, message signs, scoreboard headings)
are scaled by that folder's factor on top of that, because at Java size they look
too large on phones.

Uses ImageMagick 7 (magick) for all image operations. Exits with status 1 and a
message on stderr if magick is missing, a command fails or a source texture is
missing.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from typing import Optional

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_JSON = os.path.join(REPO_ROOT, "java/assets/minecraft/font/default.json")
OUTPUT = os.path.join(REPO_ROOT, "bedrock/font/glyph_E2.png")
JAVA_ASSETS = os.path.join(REPO_ROOT, "java/assets")

GLYPH_BASE = 0xE200
GLYPH_COUNT = 0x100
CELL = 160
GRID = 16
IMG_SIZE = CELL * GRID
MAX_UPSCALE = 2.0
MIN_SCALABLE_DIMENSION = 2
PNG_RGBA = ["-type", "TrueColorAlpha", "-define", "png:color-type=6"]
# Removes only transparent edges: without the border, -trim would also cut off the colored margin of a sign.
TRIM_TRANSPARENT = ["-bordercolor", "none", "-border", "1", "-trim", "+repage"]
# Glyphs up to this Java height sit in a text line (scoreboard, chat, name tags) and get their Java size.
TEXT_LINE_HEIGHT = 9
# Bedrock draws a glyph page at a fixed density: a 256 px page (16 px cells) shows its glyphs as tall as text (8 GUI px).
ATLAS_PX_PER_GUI_PX = 2
# The flashbang fills the whole screen on Java; a Bedrock cell could only show a white square, so it stays empty.
WITHOUT_BEDROCK_GLYPH = {0xE233}
# Extra Bedrock factor for text-line glyphs from these font folders (path after the namespace): at Java size
# they are too large on phones. The Java font is not affected.
BEDROCK_SCALE_BY_DIR = {
    # LuckPerms rank prefixes and rank logos. Exactly 1/2 keeps the 2x2-pixel rank font sharp.
    "font/tags/ranks/": 0.5,
    # Signs of private messages. The envelope is drawn so that every second pixel still shows one.
    "font/tags/messages/": 0.5,
    # Sidebar headings of lobby, EnderGuns and EndOfLife (RANK, MUENZEN, SPIELZEIT, ...).
    "font/scoreboard/": 0.5,
}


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
        *TRIM_TRANSPARENT,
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


def get_java_sized_dimensions(trimmed_w: int, trimmed_h: int, cell_h: int, java_height: int,
                              extra_scale: float) -> tuple[int, int]:
    """Size of a text-line glyph on the atlas: as large as on Java, times extra_scale."""
    scale = ATLAS_PX_PER_GUI_PX * java_height / cell_h * extra_scale
    scale = min(scale, CELL / trimmed_w, CELL / trimmed_h)
    return max(1, round(trimmed_w * scale)), max(1, round(trimmed_h * scale))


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
                if GLYPH_BASE <= code < GLYPH_BASE + GLYPH_COUNT and code not in WITHOUT_BEDROCK_GLYPH:
                    glyphs[code - GLYPH_BASE] = {
                        "file_ref":   file_ref,
                        "img_row":    row_idx,
                        "img_col":    col_idx,
                        "total_rows": total_rows,
                        "total_cols": total_cols,
                        "height":     provider.get("height", 8),
                    }
    return glyphs


def create_blank_canvas(path: str) -> None:
    magick("-size", f"{IMG_SIZE}x{IMG_SIZE}", "xc:none",
           *PNG_RGBA, path)


def get_bedrock_scale(file_ref: str) -> float:
    """Extra Bedrock factor for a glyph file: the factor of its folder in BEDROCK_SCALE_BY_DIR, else 1."""
    path = file_ref.split(":", 1)[1]
    for folder, scale in BEDROCK_SCALE_BY_DIR.items():
        if path.startswith(folder):
            return scale
    return 1.0


def composite_glyph(canvas: str, src_path: str, crop: tuple[int, int, int, int],
                    dest: tuple[int, int], output: str, java_height: int, extra_scale: float) -> None:
    cell_w, cell_h, crop_x, crop_y = crop
    dest_x, dest_y = dest
    trimmed_w, trimmed_h = get_trimmed_dimensions(src_path, crop)
    if 0 < java_height <= TEXT_LINE_HEIGHT:
        target_w, target_h = get_java_sized_dimensions(trimmed_w, trimmed_h, cell_h, java_height, extra_scale)
    else:
        target_w, target_h = get_target_dimensions(trimmed_w, trimmed_h)
    offset_x = dest_x + max(0, (CELL - target_w) // 2)
    offset_y = dest_y + max(0, (CELL - target_h) // 2)
    magick(
        canvas,
        "(",
            src_path,
            "-crop", f"{cell_w}x{cell_h}+{crop_x}+{crop_y}",
            "+repage",
            *TRIM_TRANSPARENT,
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


def main() -> None:
    output = OUTPUT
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
                info["height"],
                get_bedrock_scale(info["file_ref"]),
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
