#!/usr/bin/env python3
"""Bedrock attachable for a flat Java item (parent item/generated): geometry from the texture, animations from `display`.

Needed for flat items whose texture is not 16x16: Bedrock would show them too large in the hand.
Usage (repository root, needs Pillow): python3 scripts/generate_flat_attachable.py item/utilities/molotov, then pnpm format
"""
import json
import sys
from pathlib import Path

from PIL import Image

path = sys.argv[1]
name = path.rsplit("/", 1)[1]
model = json.loads(Path(f"java/assets/enderguns/models/{path}.json").read_text())
image = Image.open(f"bedrock/textures/{path}.png").convert("RGBA")
width, height = image.size
sx, sy = 16 / width, 16 / height


def runs():
    """Opaque pixel runs per row: x, y, length."""
    for y in range(height):
        start = None
        for x in range(width + 1):
            solid = x < width and image.getpixel((x, y))[3] > 0
            if solid and start is None:
                start = x
            elif not solid and start is not None:
                yield start, y, x - start
                start = None


def cube(x, y, w):
    side = lambda px: {"uv": [px, y], "uv_size": [1, 1]}
    flat = {"uv": [x + w, y + 1], "uv_size": [-w, -1]}
    return {
        "origin": [8 - (x + w) * sx, 16 - (y + 1) * sy, -0.5],
        "size": [w * sx, sy, 1],
        "uv": {
            "north": {"uv": [x + w, y], "uv_size": [-w, 1]},
            "south": {"uv": [x, y], "uv_size": [w, 1]},
            "east": side(x + w - 1),
            "west": side(x),
            "up": flat,
            "down": flat,
        },
    }


def bone(bone_name, parent=None, **extra):
    return {"name": bone_name, **({"parent": parent} if parent else {}), **extra, "pivot": [0, 8, 0]}


geometry = {
    "format_version": "1.16.0",
    "minecraft:geometry": [{
        "description": {
            "identifier": f"geometry.endernation.{name}",
            "texture_width": width, "texture_height": height,
            "visible_bounds_width": 8, "visible_bounds_height": 8, "visible_bounds_offset": [0, 1, 0],
        },
        "bones": [
            bone("anchor", binding="c.item_slot == 'head' ? 'head' : q.item_slot_to_bone_name(c.item_slot)"),
            bone("display_x", "anchor"),
            bone("display_y", "display_x"),
            {**bone("display_z", "display_y"), "cubes": [cube(*run) for run in runs()]},
        ],
    }],
}

ANCHOR = {
    "firstperson": {"rotation": [90, 60, -40], "position": [4, 10, 4], "scale": 1.5},
    "thirdperson": {"rotation": [90, 0, 0], "position": [0, 13, -3], "scale": 1},
}


def pose(view, left):
    """Java display values in Bedrock axes; like the Java client, the left hand mirrors y/z rotation and x."""
    display = model["display"][f"{view}_{'left' if left else 'right'}hand"]
    (rx, ry, rz), (tx, ty, tz), mirror = display["rotation"], display["translation"], -1 if left else 1
    return {"loop": True, "bones": {
        "anchor": ANCHOR[view],
        "display_x": {
            "rotation": [-rx + 0, 0, 0],
            "position": [-tx * mirror + 0, ty, -tz if view == "firstperson" else tz],
            "scale": display["scale"],
        },
        "display_y": {"rotation": [0, -ry * mirror + 0, 0]},
        "display_z": {"rotation": [0, 0, rz * mirror]},
    }}


template = Path("bedrock/animations/endernation/grenade.animation.json").read_text().replace(".grenade.", f".{name}.")
animations = json.loads(template)  # head and hide_head stay as for every flat item
for view in ANCHOR:
    for left in (False, True):
        animations["animations"][f"animation.endernation.{name}.{view}_{'left' if left else 'right'}hand"] = pose(view, left)

attachable = json.loads(Path("bedrock/attachables/enderguns.item_objects_trash_bin.json").read_text().replace("trash_bin", name))
description = attachable["minecraft:attachable"]["description"]
description["identifier"] = f"enderguns:{path}"
description["textures"]["default"] = f"textures/{path}"


def write(file, data):
    Path(file).write_text(json.dumps(data, indent=4, ensure_ascii=False) + "\n")


write(f"bedrock/models/entity/endernation/generated/{name}.geo.json", geometry)
write(f"bedrock/animations/endernation/{name}.animation.json", animations)
write(f"bedrock/attachables/enderguns.{path.replace('/', '_')}.json", attachable)
