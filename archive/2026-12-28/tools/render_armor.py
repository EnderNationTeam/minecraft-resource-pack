"""Renders the armor textures of the pack onto a self drawn neutral figure and builds one overview picture.

Only an own reconstruction of how the game shows armor, not a check in the client.
Run from the repository root: python3 archive/2026-12-28/tools/render_armor.py <out.png>   (needs Pillow and numpy)
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
ASSETS = ROOT / "java/assets/enderguns/textures"
TIERS = ("iron", "diamond", "netherite")
PIECES = ("helmet", "chestplate", "leggings", "boots")
BG, PANEL, FG, MUTED = (43, 48, 55), (54, 60, 69), (236, 239, 242), (170, 177, 186)
NAMES = {"iron": "Eisen", "diamond": "Diamant", "netherite": "Netherit"}

# name: (origin, size (w, h, d), uv, mirrored)
BOXES = {
    "head": ((-4, 24, -4), (8, 8, 8), (0, 0), False),
    "body": ((-4, 12, -2), (8, 12, 4), (16, 16), False),
    "rarm": ((-8, 12, -2), (4, 12, 4), (40, 16), False),
    "larm": ((4, 12, -2), (4, 12, 4), (40, 16), True),
    "rleg": ((-4, 0, -2), (4, 12, 4), (0, 16), False),
    "lleg": ((0, 0, -2), (4, 12, 4), (0, 16), True),
}


def font(size, bold=False):
    name = "NotoSans-Bold.ttf" if bold else "NotoSans-Regular.ttf"
    for path in (f"/usr/share/fonts/noto/{name}", "/usr/share/fonts/TTF/DejaVuSans.ttf"):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default(size)


def mannequin():
    """Self drawn neutral skin, same layout as the armor sheets (64x32)."""
    img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def fill(x, y, w, h, c):
        d.rectangle((x, y, x + w - 1, y + h - 1), fill=c + (255,))

    skin, hair, shirt, trousers = (196, 146, 114), (84, 62, 48), (92, 96, 104), (66, 70, 80)
    fill(0, 8, 32, 8, skin)
    fill(8, 0, 16, 8, hair)
    fill(0, 8, 32, 2, hair)
    fill(24, 8, 8, 6, hair)
    for x in (9, 13):
        fill(x, 12, 2, 1, (240, 240, 240))
    fill(10, 12, 1, 1, (52, 62, 110))
    fill(13, 12, 1, 1, (52, 62, 110))
    fill(11, 14, 2, 1, (150, 100, 80))
    fill(16, 16, 24, 16, shirt)
    fill(40, 16, 16, 16, skin)
    fill(40, 20, 16, 4, shirt)
    fill(0, 16, 16, 16, trousers)
    return img


def faces(origin, size, uv, mirrored, grow):
    """Yields (corner, u edge, v edge, uv rect, flip, light) per box face."""
    x0, y0, z0 = (o - grow for o in origin)
    w, h, d = size
    W, H, D = w + 2 * grow, h + 2 * grow, d + 2 * grow
    u, v = uv
    x1, y1, z1 = x0 + W, y0 + H, z0 + D
    right = (u, v + d, d, h)
    left = (u + d + w, v + d, d, h)
    if mirrored:
        right, left = left, right
    yield (x0, y1, z1), (W, 0, 0), (0, -H, 0), (u + d, v + d, w, h), mirrored, 0.97
    yield (x1, y1, z0), (-W, 0, 0), (0, -H, 0), (u + d + w + d, v + d, w, h), mirrored, 0.86
    yield (x0, y1, z0), (0, 0, D), (0, -H, 0), right if not mirrored else left, mirrored, 0.74
    yield (x1, y1, z1), (0, 0, -D), (0, -H, 0), left if not mirrored else right, mirrored, 0.74
    yield (x0, y1, z0), (W, 0, 0), (0, 0, D), (u + d, v, w, d), mirrored, 1.08
    yield (x0, y0, z1), (W, 0, 0), (0, 0, -D), (u + d + w, v, w, d), mirrored, 0.6


def render(layers, yaw, pitch, scale, supersample=3):
    """Orthographic z-buffer render; layers = [(texture, grow, part names)]."""
    s = scale * supersample
    width, height = int(24 * s), int(38 * s)
    color = np.zeros((height, width, 4), np.float32)
    depth = np.full((height, width), -1e9, np.float32)
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

    def project(p, offset=True):
        x, y, z = p
        y = y - 16 if offset else y
        x, z = x * cy + z * sy, -x * sy + z * cy
        y, z = y * cp - z * sp, y * sp + z * cp
        if offset:
            return np.array([width / 2 + x * s, height / 2 - y * s, z])
        return np.array([x * s, -y * s, z])

    for texture, grow, parts in layers:
        tex = np.asarray(texture, np.float32)
        k = tex.shape[1] // 64
        for part in parts:
            for corner, eu, ev, (tu, tv, tw, th), flip, light in faces(*BOXES[part], grow):
                o, a, b = project(corner), project(eu, False), project(ev, False)
                det = a[0] * b[1] - a[1] * b[0]
                if det <= 1e-6:  # back face
                    continue
                pts = np.array([o[:2], o[:2] + a[:2], o[:2] + b[:2], o[:2] + a[:2] + b[:2]])
                lo = np.maximum(np.floor(pts.min(0)).astype(int), 0)
                hi = np.minimum(np.ceil(pts.max(0)).astype(int), [width, height])
                ys, xs = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]]
                dx, dy = xs + 0.5 - o[0], ys + 0.5 - o[1]
                fu = (dx * b[1] - dy * b[0]) / det
                fv = (dy * a[0] - dx * a[1]) / det
                inside = (fu >= 0) & (fu < 1) & (fv >= 0) & (fv < 1)
                su = 1 - fu - 1e-6 if flip else fu
                ti = np.clip((tu * k + su * tw * k).astype(int), tu * k, (tu + tw) * k - 1)
                tj = np.clip((tv * k + fv * th * k).astype(int), tv * k, (tv + th) * k - 1)
                sample = tex[tj, ti]
                z = o[2] + fu * a[2] + fv * b[2]
                view = (slice(lo[1], hi[1]), slice(lo[0], hi[0]))
                win = inside & (sample[..., 3] > 127) & (z > depth[view] + 1e-3)
                shaded = sample.copy()
                shaded[..., :3] = np.clip(shaded[..., :3] * light, 0, 255)
                color[view][win] = shaded[win]
                depth[view][win] = z[win]
    img = Image.fromarray(color.astype(np.uint8), "RGBA")
    return img.resize((width // supersample, height // supersample), Image.LANCZOS)


def texture(layer, tier):
    return Image.open(ASSETS / "entity/equipment" / layer / f"{tier}.png").convert("RGBA")


def figure(tier, yaw, pitch, scale):
    parts = list(BOXES)
    layers = [
        (mannequin(), 0.0, parts),
        (texture("humanoid_leggings", tier), 0.5, ["body", "rleg", "lleg"]),
        (texture("humanoid", tier), 1.0, parts),
    ]
    return render(layers, yaw, pitch, scale)


def icon(tier, piece, size):
    path = ASSETS / "item/armor" / f"{tier}_{piece}.png"
    return Image.open(path).convert("RGBA").resize((size, size), Image.NEAREST)


def text(d, xy, value, size=20, color=FG, bold=False, anchor="mm"):
    d.text(xy, value, font=font(size, bold), fill=color, anchor=anchor)


def paste(img, sprite, cx, cy):
    img.alpha_composite(sprite, (int(cx - sprite.width / 2), int(cy - sprite.height / 2)))


def landscape(w, h):
    """Simple sky / stone wall / grass backdrop to judge the look from far away."""
    img = Image.new("RGBA", (w, h), (150, 186, 232, 255))
    d = ImageDraw.Draw(img)
    d.rectangle((0, int(h * 0.42), w, h), fill=(128, 128, 126, 255))
    d.rectangle((0, int(h * 0.72), w, h), fill=(104, 148, 72, 255))
    return img


def overview(out):
    col, left = 340, 150
    width = left + 3 * col + 20
    img = Image.new("RGBA", (width, 1730), BG + (255,))
    d = ImageDraw.Draw(img)
    text(d, (width / 2, 34), "Eigene R\u00fcstung \u2013 Weste, Hose, Schuhe aus Entwurf 1, Helm aus Entwurf 2", 26, bold=True)
    for i, tier in enumerate(TIERS):
        x = left + i * col
        d.rounded_rectangle((x + 8, 70, x + col - 8, 1430), 14, fill=PANEL)
        cx = x + col / 2
        text(d, (cx, 100), NAMES[tier], 26, bold=True)
        paste(img, figure(tier, 30, 14, 11), cx, 325)
        paste(img, figure(tier, 0, 0, 11), cx, 745)
        paste(img, figure(tier, 210, 14, 11), cx, 1165)
        for j, piece in enumerate(PIECES):
            paste(img, icon(tier, piece, 64), x + 46 + j * 83, 1477)
    for y, label in ((325, "schr\u00e4g"), (745, "vorne"), (1165, "hinten"), (1477, "Inventar")):
        text(d, (left / 2, y), label, 22, bold=True)
    for i, label in enumerate(("Helm", "Brust", "Hose", "Schuhe")):
        for c in range(3):
            text(d, (left + c * col + 46 + i * 83, 1528), label, 15, MUTED)
    text(d, (left / 2, 1628), "aus der", 22, bold=True)
    text(d, (left / 2, 1656), "Entfernung", 22, bold=True)
    far = landscape(3 * col - 16, 150)
    for i, tier in enumerate(TIERS):
        cx = far.width * (i + 0.5) / 3
        paste(far, figure(tier, 25, 8, 2), cx - 28, 77)
        paste(far, figure(tier, 205, 8, 2), cx + 28, 77)
    img.alpha_composite(far, (left + 8, 1558))
    text(d, (width / 2, 1720), "Nachbau auf neutraler Figur, nicht im Spiel aufgenommen; ohne Verzauberungsglanz.", 15, MUTED)
    img.convert("RGB").save(out, optimize=True)


if __name__ == "__main__":
    overview(Path(sys.argv[1]))
