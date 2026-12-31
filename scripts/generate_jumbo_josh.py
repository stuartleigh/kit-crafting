# /// script
# dependencies = ["pillow"]
# ///
"""Regenerate Jumbo Josh's voxel model and skin with uv run scripts/generate_jumbo_josh.py."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

RP = Path(__file__).resolve().parents[1] / "kit_of_kitten_rp"
SWATCHES = {
    "green": (28, 152, 60), "light": (40, 169, 69), "shade": (18, 129, 55),
    "dark": (13, 108, 52), "white": (232, 241, 223), "pupil": (20, 23, 30),
    "shine": (255, 255, 245), "mud": (146, 83, 44),
}


def skin():
    rng = Random(83)
    atlas = Image.new("RGB", (256, 256))
    for i, (name, color) in enumerate(SWATCHES.items()):
        tile = Image.new("RGB", (64, 64))
        for y in range(64):
            for x in range(64):
                shade = rng.randint(-5, 5)
                if i < 4:
                    shade += rng.choice([-5, 0, 0, 0, 4]) + (8 - y // 3)
                tile.putpixel((x, y), tuple(c + shade for c in color))
        if i < 4:
            draw = ImageDraw.Draw(tile)
            for _ in range(84):
                x, y = rng.randrange(64), rng.randrange(64)
                d = rng.choice([-16, -10, 12, 18])
                draw.rectangle((x, y, x + rng.randrange(1, 4), y + rng.randrange(2)),
                               tuple(c + d for c in color))
        atlas.paste(tile, (i % 4 * 64, i // 4 * 64))

    # One continuous front across the stepped cheeks. Four pixels per model unit.
    face = Image.new("RGB", (104, 56))
    for y in range(56):
        for x in range(104):
            shade = int(17 - 0.009 * (x - 51.5)**2 - 0.021 * (y - 18)**2) + rng.randint(-6, 6)
            face.putpixel((x, y), (max(8, 28 + shade), 152 + shade, 60 + shade))
    draw = ImageDraw.Draw(face)
    for x in range(8, 96):
        edge = abs(x - 51.5) / 44
        top = 30 - round(3 * edge**2)
        low = 49 - round(15 * edge**2)
        draw.line((x, top - 1, x, low + 1), "#0d602c")
        draw.line((x, top, x, low), "#0d1919")
        if 10 <= x <= 93:
            gap = (x - 10) % 6 in (0, 5)
            draw.line((x, top, x, top + 5 - gap), "#b3c4b7" if gap else "#f3f5df")
            draw.point((x, top), "#cbd8cb")
        if 16 <= x <= 87:
            gap = (x - 16) % 6 in (0, 5)
            draw.line((x, low, x, low - 4 + gap), "#9bac9f" if gap else "#dfe8d9")
            draw.point((x, low), "#9bac9f")
    atlas.paste(face, (0, 128))
    atlas.save(RP / "textures/entity/kit_of_kitten_jumbo_josh.png")


def box(x, y, z, w, h, d, color="green", roll=0):
    """Centre horizontally, anchor at the bottom and use the skin's shared swatches."""
    slot = list(SWATCHES).index(color)
    uv = [slot % 4 * 64, slot // 4 * 64]
    cube = {"origin": [round(x - w/2, 3), y, round(z - d/2, 3)], "size": [w, h, d], "uv": uv}
    if roll:
        cube.update(pivot=[x, y + h/2, z], rotation=[0, 0, roll])
    return cube


def head():
    parts = [box(0, 46, -3, 22, 1, 14, "light"), box(0, 47, -3, 17, 1, 11, "light"),
             box(0, 31, -3, 16, 1, 12, "shade")]
    for y, h, w in [(32, 1, 20), (33, 2, 24), (35, 9, 26), (44, 2, 24)]:
        cube = box(0, y, -3, w, h, 16)
        cube["uv"] = {side: {"uv": [0, 0], "uv_size": [width, height]}
                      for side, width, height in [("west", 16, h), ("east", 16, h), ("south", w, h),
                                                  ("up", w, 16), ("down", w, 16)]}
        cube["uv"]["north"] = {"uv": [52 - w*2, 128 + (46-y-h)*4], "uv_size": [w*4, h*4]}
        parts.append(cube)
    for s in (-1, 1):
        parts.append(box(13.5*s, 36, -3, 1, 7, 12))
        # Raised eye rims, inset dark pupils and a tiny square catchlight.
        x = s * 6
        for y, h, w in [(39.5, 1, 4), (40.5, 4, 6), (44.5, 1, 4)]:
            parts.append(box(x, y, -11.4, w, h, 1, "white"))
        for y, h, w in [(40.5, 0.5, 3), (41, 3, 4), (44, 0.5, 3)]:
            parts.append(box(x - s*0.25, y, -12.1, w, h, 0.6, "pupil"))
        parts.append(box(x - s*0.25 - 0.8, 42.8, -12.45, 0.85, 0.85, 0.2, "shine"))
    return parts


def model():
    bones = []

    def bone(name, parent, pivot, cubes):
        entry = {"name": name, "pivot": pivot, "cubes": cubes}
        if parent:
            entry["parent"] = parent
        bones.append(entry)

    bone("torso", None, [0, 12, 0], [
        box(0, 9, 1, 12, 2, 10, "shade"), box(0, 11, 1, 16, 4, 12, "shade"),
        box(0, 15, 0, 18, 6, 14), box(0, 21, -0.5, 19, 7, 14),
        box(0, 28, -1, 18, 2, 12, "light"), box(0, 30, -2, 15, 4, 11, "shade"),
    ])
    bone("head", "torso", [0, 32, -2], head())
    for side, s in (("left", 1), ("right", -1)):
        bone(side + "_leg", None, [s*5, 12, 1], [
            box(s*5, 2, 0.75, 5, 10, 6, "shade"), box(s*5, 0, 0, 6, 3, 8),
            box(s*5, 0, -4.5, 4, 2, 1, "shade"),
        ])
        bone(side + "_arm", "torso", [s*10, 28, -1], [
            box(s*10.5, 24, -1, 7, 6, 9), box(s*10, 30, -1, 5, 1, 6, "light"),
            box(s*13, 16, -1, 7, 12, 8, roll=-s*28),
        ])
        bone(side + "_forearm", side + "_arm", [s*16, 17, -1], [
            box(s*16, 13, -1, 7, 6, 7), box(s*16.5, 6, -2, 8, 10, 9),
            box(s*16, 3, -4, 9, 6, 10.25), box(s*11, 5, -6, 3, 4, 5, "light", s*18),
        ])
        fingers = [box(s*(13 + i*3), 1 if i == 1 else 1.5, -5, 3, 4, 9, "shade") for i in range(3)]
        if side == "left":
            for x, y, w in [(12.5, 1.5, 2), (15, 1, 2), (17, 1.5, 1), (19, 1.5, 2),
                            (14.5, 2, 1), (18, 2.7, 1), (13, 3.6, 0.5), (16, 4, 0.7)]:
                fingers.append(box(x, y, -9.55, w, 0.7, 0.2, "mud"))
        bone(side + "_fist", side + "_forearm", [s*16, 6, -4], fingers)

    desc = {"identifier": "geometry.kit_of_kitten.jumbo_josh",
            "texture_width": 256, "texture_height": 256,
            "visible_bounds_width": 6, "visible_bounds_height": 5, "visible_bounds_offset": [0, 1.75, 0]}
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": bones}]}


if __name__ == "__main__":
    skin()
    path = RP / "models/entity/jumbo_josh.geo.json"
    path.write_text(json.dumps(model(), indent=2) + "\n")
