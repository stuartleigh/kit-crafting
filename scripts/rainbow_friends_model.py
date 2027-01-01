"""Shared geometry and texture helpers for the Rainbow Friends generators."""
import json
from pathlib import Path
from random import Random

from PIL import Image

RP = Path(__file__).resolve().parents[1] / "rainbow_friends_rp"


def skin(colors):
    rng = Random(192)
    atlas = Image.new("RGB", (256, 256))
    for i, (name, color) in enumerate(colors.items()):
        rgb = bytes.fromhex(color)
        for y in range(64):
            for x in range(64):
                shade = 0
                if name not in ("eye", "ink", "glint", "rim"):
                    shade = rng.choice([-7, -3, 0, 0, 0, 3, 6]) + max(-7, 5 - y // 2)
                atlas.putpixel((i % 4 * 64 + x, i // 4 * 64 + y),
                               tuple(max(0, min(255, v + shade)) for v in rgb))
    return atlas


def box(colors, color, x, y, z, w, h, d):
    """Anchor a cuboid at the centre of its bottom face."""
    if 2*(w+d) > 64 or h+d > 64:
        raise ValueError(f"{color} box {w} x {h} x {d} exceeds its 64px texture tile")
    tile = list(colors).index(color)
    return {"origin": [round(x - w/2, 3), y, round(z - d/2, 3)], "size": [w, h, d],
            "uv": [tile % 4 * 64, tile // 4 * 64]}


class Model:
    def __init__(self):
        self.bones = []

    def bone(self, name, parent, pivot, cubes):
        entry = {"name": name, "pivot": pivot, "cubes": cubes}
        if parent:
            entry["parent"] = parent
        self.bones.append(entry)

    def save(self, name, colors, width, height, center):
        desc = {"identifier": f"geometry.rainbow_friends.{name}", "texture_width": 256,
                "texture_height": 256, "visible_bounds_width": width,
                "visible_bounds_height": height, "visible_bounds_offset": [0, center, 0]}
        model = {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": self.bones}]}
        skin(colors).save(RP / f"textures/entity/rainbow_friends_{name}.png")
        (RP / f"models/entity/{name}.geo.json").write_text(json.dumps(model, indent=2) + "\n")
