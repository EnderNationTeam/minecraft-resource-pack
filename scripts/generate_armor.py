"""Draws the own armor of EnderGuns (iron, diamond, netherite) and writes every file that belongs to it.

The helmet is closed, chestplate, leggings and boots are vest, fabric and plates. Java gets equipment assets and item
models, Bedrock gets attachables and item pictures; both use the same PNG bytes. Textures have twice the vanilla
resolution (128x64), the box layout is the vanilla one.

Run: python3 scripts/generate_armor.py, then pnpm format   (needs Pillow)
The Geyser mappings, bedrock/textures/item_texture.json and scripts/java-base-items.mjs name the same files by hand.
"""

import json
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
S = 2  # pixels per model unit
TIERS = ("iron", "diamond", "netherite")
# Bedrock geometry and the flag that hides the vanilla layer, per piece.
BEDROCK_PARTS = {
    "helmet": ("geometry.player.armor.helmet", "helmet"),
    "chestplate": ("geometry.player.armor.chestplate", "chest"),
    "leggings": ("geometry.player.armor.leggings", "leg"),
    "boots": ("geometry.player.armor.boots", "boot"),
}


def ramp(*colors):
    """outline, dark, base, light, highlight"""
    return [c + (255,) for c in colors]


METAL = {
    "iron": ramp((74, 78, 86), (122, 128, 137), (171, 177, 185), (207, 212, 218), (240, 243, 246)),
    "diamond": ramp((10, 70, 82), (21, 124, 136), (42, 184, 190), (104, 224, 224), (204, 252, 250)),
    "netherite": ramp((14, 12, 18), (32, 28, 38), (51, 45, 59), (76, 68, 88), (112, 101, 128)),
}
CLOTH = {
    "iron": ramp((44, 45, 36), (70, 72, 58), (92, 94, 76), (112, 114, 93), (134, 136, 112)),
    "diamond": ramp((12, 24, 40), (22, 42, 62), (32, 58, 82), (44, 76, 102), (62, 98, 124)),
    "netherite": ramp((10, 9, 12), (20, 18, 24), (29, 26, 34), (40, 36, 46), (56, 50, 64)),
}
SUIT = ramp((16, 17, 20), (28, 30, 35), (41, 44, 50), (56, 60, 68), (76, 81, 90))
VIOLET = ramp((58, 14, 96), (110, 36, 178), (164, 70, 250), (204, 134, 255), (242, 218, 255))
AMBER = ramp((92, 42, 6), (168, 86, 10), (236, 140, 24), (255, 188, 70), (255, 232, 170))
CYAN = ramp((20, 96, 130), (62, 172, 208), (132, 232, 250), (196, 250, 255), (255, 255, 255))
GLOW = {"iron": AMBER, "diamond": CYAN, "netherite": VIOLET}


class Face:
    def __init__(self, image, x, y, w, h):
        self.image, self.box = image, (x * S, y * S, (x + w) * S, (y + h) * S)
        self.w, self.h = w * S, h * S
        self.c = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.c)

    def rect(self, x0, y0, x1, y1, color):
        """Half open rectangle."""
        if x1 > x0 and y1 > y0:
            self.d.rectangle((x0, y0, x1 - 1, y1 - 1), fill=color)

    def clear(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, (0, 0, 0, 0))

    def plate(self, x0, y0, x1, y1, r, cut=0):
        """Bevelled plate; cut removes the corner pixels."""
        self.rect(x0, y0, x1, y1, r[2])
        self.rect(x0, y0, x1, y0 + 1, r[4])
        self.rect(x0, y0 + 1, x0 + 1, y1, r[3])
        self.rect(x1 - 1, y0 + 1, x1, y1, r[1])
        self.rect(x0, y1 - 1, x1, y1, r[0])
        if cut:
            for cx, cy in ((x0, y0), (x1 - 1, y0), (x0, y1 - 1), (x1 - 1, y1 - 1)):
                self.d.point((cx, cy), fill=r[0])

    def cloth(self, y0, y1, r):
        """Plain fabric over the whole width with soft edges."""
        self.rect(0, y0, self.w, y1, r[2])
        self.rect(0, y0, 1, y1, r[3])
        self.rect(self.w - 1, y0, self.w, y1, r[1])

    def band(self, y0, y1, r):
        """A strap that runs around the box, so it has no side edges."""
        self.rect(0, y0, self.w, y1, r[2])
        self.rect(0, y0, self.w, y0 + 1, r[3])
        self.rect(0, y1 - 1, self.w, y1, r[0])

    def done(self):
        self.image.paste(self.c, self.box)


class Sheet:
    """One 64x32 equipment sheet; boxes follow the vanilla UV layout."""

    def __init__(self):
        self.image = Image.new("RGBA", (64 * S, 32 * S), (0, 0, 0, 0))
        self.faces = []

    def box(self, u, v, w, h, d):
        f = {
            "top": Face(self.image, u + d, v, w, d),
            "bottom": Face(self.image, u + d + w, v, w, d),
            "right": Face(self.image, u, v + d, d, h),
            "front": Face(self.image, u + d, v + d, w, h),
            "left": Face(self.image, u + d + w, v + d, d, h),
            "back": Face(self.image, u + d + w + d, v + d, w, h),
        }
        self.faces += f.values()
        return f

    def head(self):
        return self.box(0, 0, 8, 8, 8)

    def body(self):
        return self.box(16, 16, 8, 12, 4)

    def arm(self):
        return self.box(40, 16, 4, 12, 4)

    def leg(self):
        return self.box(0, 16, 4, 12, 4)

    def done(self):
        for face in self.faces:
            face.done()
        return self.image


def sides(box):
    return [box[n] for n in ("right", "front", "left", "back")]


# --------------------------------------------------------------- worn armor


def helmet(tier, layer1):
    """Closed helmet with a collar in the fabric color of the vest."""
    m, g = METAL[tier], GLOW[tier]
    level = TIERS.index(tier)

    h = layer1.head()
    for f in sides(h):
        f.plate(0, 0, 16, 16, m)
    h["top"].plate(0, 0, 16, 16, m)
    h["top"].plate(5, 0, 11, 16, m)
    front = h["front"]
    front.rect(1, 1, 15, 2, m[3])
    if level == 0:  # single slit
        front.plate(1, 6, 15, 10, SUIT)
        front.rect(2, 7, 14, 9, g[2])
        front.rect(2, 7, 6, 8, g[4])
        front.plate(4, 11, 12, 16, SUIT, cut=1)
        for x in (6, 9):
            front.rect(x, 12, x + 1, 15, m[1])
    elif level == 1:  # wide V visor
        front.d.polygon([(0, 4), (15, 4), (15, 8), (9, 12), (6, 12), (0, 8)], fill=SUIT[0])
        front.d.polygon([(1, 5), (14, 5), (14, 7), (9, 10), (6, 10), (1, 7)], fill=g[2])
        front.rect(2, 5, 8, 6, g[4])
        front.plate(5, 12, 11, 16, SUIT, cut=1)
        front.rect(6, 13, 10, 14, g[1])
        h["top"].rect(7, 1, 9, 15, g[2])
        h["back"].rect(7, 1, 9, 10, g[2])
    else:  # T visor with horns painted on the shell
        front.rect(1, 5, 15, 11, SUIT[0])
        front.rect(5, 10, 11, 16, SUIT[0])
        front.rect(2, 6, 14, 9, VIOLET[2])
        front.rect(6, 9, 10, 15, VIOLET[2])
        front.rect(3, 6, 13, 7, VIOLET[3])
        front.rect(7, 7, 9, 13, VIOLET[4])
        for i in range(4):
            front.rect(i, 3 - i, i + 3, 5 - i, VIOLET[2])
            front.rect(13 - i, 3 - i, 16 - i, 5 - i, VIOLET[2])
        h["top"].rect(7, 0, 9, 16, VIOLET[2])
        for x in (1, 13):
            h["top"].rect(x, 9, x + 2, 16, VIOLET[1])
        h["back"].rect(7, 0, 9, 12, VIOLET[2])
    for f, mirrored in ((h["right"], False), (h["left"], True)):
        flip = (lambda a, b: (16 - b, 16 - a)) if mirrored else (lambda a, b: (a, b))
        f.plate(flip(3, 11)[0], 5, flip(3, 11)[1], 13, m, cut=1)
        f.plate(flip(5, 9)[0], 7, flip(5, 9)[1], 11, SUIT)
        f.rect(flip(6, 8)[0], 8, flip(6, 8)[1], 10, g[2])
        f.rect(flip(11, 16)[0], 6, flip(11, 16)[1], 8, SUIT[0])
        if level == 2:
            for i in range(6):
                a, b = flip(10 - i * 2, 13 - i * 2)
                f.rect(a, 4 - i // 2, b, 5 - i // 2, VIOLET[2])
    h["back"].plate(3, 11, 13, 15, SUIT)
    h["back"].rect(5, 12, 11, 13, g[2])
    collar = CLOTH[tier]
    for name in ("right", "left", "back"):
        h[name].band(14, 16, collar)
    for x in (0, 13):  # the breathing grill stays visible
        front.rect(x, 14, x + 3, 16, collar[2])
        front.rect(x, 14, x + 3, 15, collar[3])
        front.rect(x, 15, x + 3, 16, collar[0])


def body(tier, layer1, layer2):
    """Vest, sleeves and boots on layer 1, trousers and belt on layer 2."""
    m, c, g = METAL[tier], CLOTH[tier], GLOW[tier]
    level = TIERS.index(tier)

    # plate carrier
    b = layer1.body()
    for f in sides(b):
        f.cloth(0, 21, c)
    b["top"].rect(0, 0, 16, 8, c[2])
    for name in ("front", "back"):
        for x in (2, 11):
            b[name].plate(x, 0, x + 3, 8, SUIT)
        b["top"].plate(2, 0, 5, 8, SUIT)
        b["top"].plate(11, 0, 14, 8, SUIT)
    front, back = b["front"], b["back"]
    if level:
        for x in (2, 11):
            front.rect(x, 2, x + 3, 4, m[3])
    front.plate(2 - min(level, 1), 5, 14 + min(level, 1), 13, m, cut=1)
    for x in (1, 6, 11):  # magazine pouches
        front.plate(x, 13, x + 4, 20, c, cut=1)
        front.rect(x, 15, x + 4, 16, c[0])
        front.rect(x + 1, 13, x + 3, 15, m[2] if level else SUIT[2])
    front.plate(4, 7, 8, 9, SUIT)  # name patch
    if level == 0:
        front.rect(10, 7, 12, 11, AMBER[2])
    if level == 1:
        front.rect(2, 10, 14, 11, m[0])
        front.rect(9, 6, 13, 9, m[0])
        front.rect(10, 7, 12, 8, CYAN[3])
    if level == 2:
        front.plate(1, 5, 15, 13, m, cut=1)
        for i in range(4):  # violet chevron
            front.rect(3 + i, 6 + i, 5 + i, 8 + i, VIOLET[2])
            front.rect(11 - i, 6 + i, 13 - i, 8 + i, VIOLET[2])
        front.rect(7, 9, 9, 12, VIOLET[3])
        for x in (1, 6, 11):
            front.rect(x + 1, 17, x + 3, 18, VIOLET[2])
    back.plate(2, 3, 14, 12, m, cut=1)
    back.plate(3, 12, 13, 20, c, cut=1)
    back.band(15, 16, SUIT)
    if level == 0:
        back.plate(10, 1, 13, 9, SUIT)  # radio
        back.rect(11, 2, 12, 3, AMBER[2])
    elif level == 1:
        back.plate(5, 5, 11, 10, SUIT)
        back.rect(6, 6, 10, 7, CYAN[2])
        back.rect(6, 8, 10, 9, CYAN[1])
    else:
        back.plate(6, 3, 10, 20, SUIT)
        for y in (5, 9, 13, 17):
            back.rect(7, y, 9, y + 2, VIOLET[2])
    for f in (b["right"], b["left"]):
        f.band(11, 14, SUIT)
        f.band(16, 19, SUIT)
        if level:
            f.plate(0, 10, 8, 20, m, cut=1)
            f.band(14, 16, SUIT)
        if level == 2:
            f.rect(1, 17, 7, 18, VIOLET[2])

    # arms: shoulder plates grow with the tier
    a = layer1.arm()
    depth = (7, 9, 11)[level]
    for f in sides(a):
        f.cloth(0, 20, c)
        f.plate(0, 0, 8, depth, m, cut=1)
        if level:
            f.rect(1, depth - 4, 7, depth - 3, m[0])
            f.rect(1, depth - 3, 7, depth - 2, m[3])
        if level == 2:
            f.rect(1, 2, 7, 4, VIOLET[2])
            f.rect(0, depth - 2, 8, depth - 1, VIOLET[1])
        f.band(18, 20, SUIT)
    a["top"].plate(0, 0, 8, 8, m)
    a["top"].plate(2, 2, 6, 6, m if level < 2 else VIOLET)
    for name in ("right", "front", "back"):
        f = a[name]
        if level:
            f.plate(1, 13, 7, 19, m, cut=1)
        else:
            f.plate(1, 14, 7, 17, c)
        if level == 2 and name != "back":
            f.rect(3, 14, 5, 18, VIOLET[2])

    # boots
    boot = layer1.leg()
    for f in sides(boot):
        f.plate(0, 15, 8, 23, SUIT)
        f.band(15, 17, m)
        f.rect(0, 22, 8, 24, SUIT[0])
        if level == 2:
            f.rect(1, 18, 7, 19, VIOLET[2])
    boot["front"].plate(0, 19, 8, 23, m, cut=1)
    for y in (17, 18):
        boot["front"].rect(2, y, 6, y + 1, SUIT[4] if y == 17 else SUIT[1])
    boot["bottom"].rect(0, 0, 8, 8, SUIT[0])

    # leggings and belt
    leg = layer2.leg()
    for f in sides(leg):
        f.cloth(0, 19, c)
        f.band(8, 9, c[:2] + [c[1]] * 3)
    leg["top"].rect(0, 0, 8, 8, c[2])
    f = leg["right"]
    f.plate(1, 2, 7, 9, c if level == 0 else m, cut=1)  # thigh pouch or plate
    f.rect(1, 4, 7, 5, SUIT[1])
    if level == 2:
        f.rect(3, 5, 5, 8, VIOLET[2])
    for name in ("front", "right", "left"):
        leg[name].band(11, 12, SUIT)
    knee = leg["front"]
    knee.plate(0 if level else 1, 9, 8 if level else 7, 15 if level else 14, m, cut=1)
    if level == 1:
        knee.rect(2, 11, 6, 12, CYAN[3])
    if level == 2:
        knee.rect(2, 11, 6, 13, VIOLET[2])
        knee.rect(3, 10, 5, 14, VIOLET[3])
        knee.plate(1, 2, 7, 8, m, cut=1)
    belt = layer2.body()
    for f in sides(belt):
        f.plate(0, 18, f.w, 22, SUIT)
        f.cloth(22, 24, c)
        for x in range(1, f.w - 3, 6):
            f.plate(x, 18, x + 4, 23, c, cut=1)
    belt["front"].plate(6, 18, 10, 22, m)
    belt["front"].rect(7, 19, 9, 21, g[2])


# --------------------------------------------------------------- inventory pictures (32x32)

def shaded(polys, r, holes=()):
    """Silhouette from polygons with outline and bevel."""
    mask = Image.new("1", (32, 32), 0)
    d = ImageDraw.Draw(mask)
    for p in polys:
        d.polygon(p, fill=1)
    for p in holes:
        d.polygon(p, fill=0)
    out = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    def on(x, y):
        return 0 <= x < 32 and 0 <= y < 32 and mask.getpixel((x, y))

    for y in range(32):
        for x in range(32):
            if not on(x, y):
                continue
            if not (on(x - 1, y) and on(x + 1, y) and on(x, y - 1) and on(x, y + 1)):
                color = r[0]
            elif not on(x, y - 2) or not on(x - 2, y):
                color = r[4] if not on(x, y - 2) else r[3]
            elif not on(x + 2, y) or not on(x, y + 2):
                color = r[1]
            else:
                color = r[2]
            out.putpixel((x, y), color)
    return out


def part(img, polys, r):
    img.alpha_composite(shaded(polys, r))


def bar(img, box, color):
    ImageDraw.Draw(img).rectangle(box, fill=color)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def icons(tier):
    """The inventory pictures, keyed by piece."""
    m, c, g = METAL[tier], CLOTH[tier], GLOW[tier]
    level = TIERS.index(tier)

    helmet = shaded([[(10, 3), (21, 3), (27, 9), (27, 23), (22, 28), (9, 28), (4, 23), (4, 9)]], m)
    part(helmet, [rect(13, 3, 18, 10)], m)
    d = ImageDraw.Draw(helmet)
    if level == 0:
        part(helmet, [rect(6, 13, 25, 18)], SUIT)
        bar(helmet, (8, 15, 23, 16), g[2])
        part(helmet, [rect(11, 20, 20, 27)], SUIT)
    elif level == 1:
        d.polygon([(5, 11), (26, 11), (26, 15), (18, 21), (13, 21), (5, 15)], fill=SUIT[0])
        d.polygon([(7, 13), (24, 13), (24, 14), (17, 19), (14, 19), (7, 14)], fill=g[2])
        bar(helmet, (8, 13, 15, 13), g[4])
        bar(helmet, (15, 4, 16, 9), g[2])
    else:
        bar(helmet, (6, 11, 25, 18), SUIT[0])
        bar(helmet, (12, 17, 19, 27), SUIT[0])
        bar(helmet, (8, 13, 23, 16), VIOLET[2])
        bar(helmet, (14, 16, 17, 25), VIOLET[2])
        bar(helmet, (15, 14, 16, 22), VIOLET[4])
        part(helmet, [[(1, 1), (6, 4), (10, 9), (7, 10), (2, 6)]], VIOLET)
        part(helmet, [[(30, 1), (25, 4), (21, 9), (24, 10), (29, 6)]], VIOLET)

    w = (0, 1, 3)[level]
    chest = shaded([[(7, 3), (12, 3), (13, 8), (18, 8), (19, 3), (24, 3), (25, 12), (27, 14), (26, 29), (5, 29), (4, 14), (6, 12)]], c)
    part(chest, [[(6 - w // 2, 3), (12, 3), (12, 7), (5 - w, 9 + w), (1 if level == 2 else 4 - w, 9 + w), (2, 6)]], m)
    part(chest, [[(25 + w // 2, 3), (19, 3), (19, 7), (26 + w, 9 + w), (30 if level == 2 else 27 + w, 9 + w), (29, 6)]], m)
    part(chest, [rect(8, 10, 23, 19)], m)
    for x in (6, 13, 20):
        part(chest, [rect(x, 20, x + 5, 27)], c)
        bar(chest, (x + 1, 23, x + 4, 23), VIOLET[2] if level == 2 else SUIT[1])
    if level == 0:
        bar(chest, (19, 13, 20, 16), AMBER[2])
    elif level == 1:
        bar(chest, (17, 13, 20, 15), m[0])
        bar(chest, (18, 14, 19, 14), CYAN[3])
    else:
        d = ImageDraw.Draw(chest)
        d.line([(10, 11), (15, 16), (16, 16), (21, 11)], fill=VIOLET[2], width=2)
        bar(chest, (15, 15, 16, 18), VIOLET[3])

    legs = shaded([[(7, 3), (24, 3), (26, 29), (18, 29), (16, 13), (15, 13), (13, 29), (5, 29)]], c)
    part(legs, [rect(7, 3, 24, 8)], SUIT)
    part(legs, [rect(13, 3, 18, 8)], m)
    bar(legs, (15, 5, 16, 6), g[2])
    for x in (7, 18):
        part(legs, [rect(x, 17, x + 6, 23)], m)
        if level == 2:
            bar(legs, (x + 2, 19, x + 4, 21), VIOLET[2])
        if level == 1:
            bar(legs, (x + 2, 20, x + 4, 20), CYAN[3])
    if level:
        part(legs, [rect(5, 10, 10, 16)], m)
        part(legs, [rect(21, 10, 26, 16)], m)

    boots = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for x in (2, 17):
        part(boots, [[(x + 2, 7), (x + 10, 7), (x + 10, 18), (x + 13, 21), (x + 13, 26), (x, 26), (x, 21), (x + 2, 18)]], SUIT)
        part(boots, [rect(x + 2, 7, x + 10, 11)], m)
        part(boots, [[(x + 5, 20), (x + 11, 20), (x + 13, 22), (x + 13, 25), (x + 5, 25)]], m)
        bar(boots, (x, 25, x + 13, 26), SUIT[0])
        for y in (13, 16):
            bar(boots, (x + 4, y, x + 8, y), VIOLET[2] if level == 2 else SUIT[4])

    return {"helmet": helmet, "chestplate": chest, "leggings": legs, "boots": boots}


# --------------------------------------------------------------- textures and files


def sheets(tier):
    layer1, layer2 = Sheet(), Sheet()
    helmet(tier, layer1)
    body(tier, layer1, layer2)
    return layer1.done(), layer2.done()


def write_png(image, path):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    image.save(target, optimize=True)


def write_json(data, path):
    target = ROOT / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")


def write_java(name, layer1, layer2, pictures):
    """Equipment asset for the worn look, item definition and model for the inventory."""
    assets = "java/assets/enderguns"
    write_png(layer1, f"{assets}/textures/entity/equipment/humanoid/{name}.png")
    write_png(layer2, f"{assets}/textures/entity/equipment/humanoid_leggings/{name}.png")
    layers = {layer: [{"texture": f"enderguns:{name}"}] for layer in ("humanoid", "humanoid_leggings")}
    write_json({"layers": layers}, f"{assets}/equipment/{name}.json")

    for piece, picture in pictures.items():
        path = f"item/armor/{name}_{piece}"
        write_png(picture, f"{assets}/textures/{path}.png")
        write_json(
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"enderguns:{path}"}},
            f"{assets}/models/{path}.json",
        )
        write_json({"model": {"type": "minecraft:model", "model": f"enderguns:{path}"}}, f"{assets}/items/{path}.json")


def attachable(name, piece, texture):
    """Same build as the armor attachables of GeyserMC Rainbow."""
    geometry, layer_flag = BEDROCK_PARTS[piece]
    return {
        "format_version": "1.10.0",
        "minecraft:attachable": {
            "description": {
                "identifier": f"enderguns:item/armor/{name}_{piece}",
                "materials": {"default": "armor", "enchanted": "armor_enchanted"},
                "textures": {"default": texture, "enchanted": "textures/misc/enchanted_actor_glint"},
                "geometry": {"default": geometry},
                "scripts": {"parent_setup": f"variable.{layer_flag}_layer_visible = 0.0;"},
                "render_controllers": ["controller.render.armor"],
            }
        },
    }


def write_bedrock(name, layer1, layer2, pictures):
    for number, layer in ((1, layer1), (2, layer2)):
        write_png(layer, f"bedrock/textures/models/armor/enderguns_{name}_{number}.png")

    for piece, picture in pictures.items():
        number = 2 if piece == "leggings" else 1
        write_png(picture, f"bedrock/textures/item/armor/{name}_{piece}.png")
        write_json(
            attachable(name, piece, f"textures/models/armor/enderguns_{name}_{number}"),
            f"bedrock/attachables/enderguns.item_armor_{name}_{piece}.json",
        )


def main():
    for name in TIERS:
        layer1, layer2 = sheets(name)
        pictures = icons(name)
        write_java(name, layer1, layer2, pictures)
        write_bedrock(name, layer1, layer2, pictures)


if __name__ == "__main__":
    main()
