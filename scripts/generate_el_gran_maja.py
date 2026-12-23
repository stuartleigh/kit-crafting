# /// script
# dependencies = ["pillow"]
# ///
"""Build El Gran Maja's rig, atlas and clips with uv run scripts/generate_el_gran_maja.py."""
import json
from math import atan2, degrees, hypot
from pathlib import Path
from random import Random

from PIL import Image

RP = Path(__file__).resolve().parents[1] / "sea_horror_kids_rp"
NAME = "sea_horror_kids.el_gran_maja"
# Each panel has a shadow, base and highlight. Low alpha lights up the eyes
# under entity_emissive without making the whole animal glow in dark water.
PANELS = {
    "back": ("101423", "202737", "323b4c", 255),
    "hide": ("2e3545", "465265", "5c697b", 255),
    "flank": ("4e596c", "697788", "8290a0", 255),
    "belly": ("89919e", "b3bcc4", "d3d8d9", 255),
    "fin": ("151b2b", "30394e", "49586e", 255),
    "lip": ("181d2d", "303647", "555e70", 255),
    "mouth": ("03040a", "090711", "140d1e", 255),
    "gum": ("74142c", "b72334", "ed4950", 255),
    "enamel": ("b4c5cf", "f2f5e9", "fffdf2", 232),
    "tip": ("cfdad8", "fffcef", "ffffff", 225),
    "socket": ("081520", "0d2534", "10404e", 255),
    "iris": ("0099ab", "00e4ee", "11fbff", 25),
    "core": ("6efffc", "c4ffff", "f1ffff", 5),
    "throat": ("250f20", "431426", "641c2a", 255),
}


def texture():
    image = Image.new("RGBA", (128, 128))
    rng = Random(42)
    for i, (name, (*colors, alpha)) in enumerate(PANELS.items()):
        shades = [(*bytes.fromhex(c), alpha) for c in colors]
        for y in range(32):
            for x in range(32):
                tone = rng.choices([0, 1, 2], [1, 14, 1])[0]
                if name in ("hide", "back", "flank"):
                    # Broken, slanting tiger stripes on the eel's sides.
                    if (x + y // 3) % 8 < 2 and y < 10 + (x // 6 % 3) * 6:
                        tone = 0
                    if y > 25 and (x + 2 * y) % 7 < 3:
                        tone = 2
                if name == "fin":
                    tone = (0, 1, 2, 1)[(x + y // 4) % 4]
                if name in ("gum", "belly", "enamel", "tip"):
                    if x == 0 or y == 0:
                        tone = 0
                    elif x == 1 or y == 1:
                        tone = 2
                image.putpixel((32 * (i % 4) + x, 32 * (i // 4) + y), shades[tone])
    image.save(RP / "textures/entity/el_gran_maja.png")


def box(x, y, z, w, h, d, panel, roll=0, tilt=0):
    """Centred boxes in model pixels. The nose points along negative Z."""
    index = list(PANELS).index(panel)
    uv = {}

    def face(width, height):
        return {"uv": [32 * (index % 4), 32 * (index // 4)],
                "uv_size": [min(32, max(3, round(n))) for n in (width, height)]}

    uv["north"] = uv["south"] = face(w, h)
    uv["east"] = uv["west"] = face(d, h)
    uv["up"] = uv["down"] = face(w, d)
    cube = {"origin": [round(n, 3) for n in (x-w/2, y-h/2, z-d/2)],
            "size": [w, h, d], "uv": uv}
    if roll or tilt:
        cube.update(pivot=[x, y, z], rotation=[tilt, 0, round(roll, 2)])
    return cube


def head():
    skull = [
        box(0, 21, 4, 43, 29, 28, "hide"),
        box(0, 31, 0, 39, 12, 32, "back"),
        box(0, 36, -4, 32, 9, 27, "hide"),
        box(0, 40, -2, 24, 4, 23, "back"),
        box(0, 34, -17, 38, 9, 10, "hide"),
        box(0, 30.5, -18, 46, 3, 12, "lip"),
        box(0, 18, -12, 46, 24, 12, "mouth"),
        box(0, 16, -17, 29, 19, 3, "throat"),
        box(0, 27.7, -20, 35, 3.6, 7, "gum"),
    ]
    jaw = [
        box(0, 6, -5, 38, 6, 33, "lip"),
        box(0, 4, -3, 31, 5, 30, "flank"),
        box(0, 2.5, -2, 23, 4, 24, "belly"),
        box(0, 10, -8, 39, 4, 21, "mouth"),
        box(0, 9.5, -19, 34, 4, 8, "gum"),
        box(0, 11, -11, 28, 3, 12, "throat"),
    ]
    for side in (-1, 1):
        # Wide cheek flares and raised corners frame the black mouth.
        skull += [
            box(22*side, 22, -4, 7, 22, 20, "lip", -side*19),
            box(24*side, 23, -15, 8, 18, 11, "mouth", -side*30),
            box(27*side, 32, -15, 16, 4, 14, "lip", side*24),
            box(32*side, 34, -14, 5, 4, 13, "hide", side*24),
            box(20*side, 28, -19, 6, 3, 6, "gum", side*10),
        ]
        # Gill covers step down behind each corner of the jaw.
        for k in range(3):
            skull.append(box(side*(21.5-k), 21, 3+5*k, 3, 23-k*2, 4,
                             "back" if k % 2 == 0 else "flank", tilt=18))
        for x, y in [(3, 35), (9, 34), (15, 36)]:
            skull += [
                box(x*side, y, -22, 5.5, 5.5, 1.5, "socket"),
                box(x*side, y, -22.9, 4, 4, 1, "iris"),
                box(x*side, y, -23.5, 2.5, 2.5, 0.6, "core"),
            ]
        # The lower rim swings as one piece from the rear of the mouth.
        for k, ((x, y), (u, v)) in enumerate([
                ((15, 5), (23, 10)), ((23, 10), (29, 21)), ((29, 21), (34, 34))]):
            angle = side * degrees(atan2(v-y, u-x))
            jaw.append(box(side*(x+u)/2, (y+v)/2, -15, round(hypot(u-x, v-y)+2, 2),
                           4, 15-k, "lip", angle))
        jaw.append(box(side*18, 11, -18, 6, 4, 7, "gum", side*22))

    # Stagger the two rows by half a tooth. Each fang narrows towards its tip.
    for sign, row, count, base, z in [(-1, skull, 14, 26.5, -22.6), (1, jaw, 13, 11, -22)]:
        for i in range(count):
            x = (i - (count-1)/2) * 2.8
            length = (10.5, 9, 11, 9.5)[i % 4] - abs(x)*0.09
            y = base + max(0, abs(x)-13)*0.22
            row.append(box(x, y + sign*length*0.3, z, 2.35, round(length*0.6, 2), 2.4, "enamel"))
            row.append(box(x, y + sign*length*0.78, z, 1.2, round(length*0.45, 2), 1.7, "tip"))
    return skull, jaw


def segment(i, z, radius):
    # Overlap the joints so the inside of a tight turn stays solid.
    r = radius
    depth = 17 + r * 0.36
    pieces = [
        box(0, 21, z, 2*r, r*1.22, depth, "hide"),
        box(0, 21+r*0.56, z, r*1.6, r*0.57, depth+0.4, "back"),
        box(0, 21-r*0.5, z, r*1.78, r*0.5, depth+0.1, "flank"),
        box(0, 21-r*0.75, z, r*1.32, r*0.36, depth+0.2, "belly"),
        box(0, 21+r*0.98, z, max(1, r*0.22), r*0.48, 18, "fin", tilt=-9),
    ]
    if i == 12:
        pieces += [
            box(0, 25, z+11, 2, 9, 21, "fin", tilt=25),
            box(0, 17, z+11, 2, 7, 20, "fin", tilt=-24),
            box(0, 21, z+10, 2.5, 7, 14, "hide"),
        ]
    return pieces


def generate():
    skull, jaw = head()
    bones = [
        {"name": "body", "pivot": [0, 21, 0]},
        {"name": "head", "parent": "body", "pivot": [0, 21, 10], "cubes": skull},
        {"name": "jaw", "parent": "head", "pivot": [0, 17, 0], "cubes": jaw},
    ]
    swim = {
        "body": {"rotation": ["variable.pitch", 0, "2 * math.sin(variable.wave)"],
                 "position": [0, "query.is_in_water ? 1.5 * math.sin(variable.wave) : 0", 0]},
        "jaw": {"rotation": ["2 + 2 * math.sin(variable.wave)", 0, 0]},
    }
    parent = "body"
    for i, radius in enumerate([18, 17, 16, 15, 14, 13, 12, 11, 10, 8, 6, 4, 3]):
        name = f"spine_{i}"
        joint = 13 + 16*i
        bones.append({"name": name, "parent": parent, "pivot": [0, 21, joint],
                      "cubes": segment(i, joint+8, radius)})
        # The first joint sets the heading. Child rotations add to their
        # parent's, so each one supplies only the change in the travelling wave.
        wave = f"math.sin(variable.wave - {i*32}) * {24+i*2}"
        yaw = wave if i == 0 else wave + " - " + previous
        swim[name] = {"rotation": [f"3 * math.sin(variable.wave - {i*32})", yaw, 0]}
        previous = wave
        parent = name
    bite = {
        "head": {"rotation": {"0.0": [0, 0, 0], "0.45": [-10, 0, 0],
                              "0.65": [4, 0, 0], "1.0": [0, 0, 0]}},
        "jaw": {"rotation": {"0.0": [0, 0, 0], "0.45": [29, 0, 0],
                             "0.65": [-4, 0, 0], "0.76": [-4, 0, 0], "1.0": [0, 0, 0]}},
        "body": {"position": {"0.0": [0, 0, 0], "0.45": [0, 0, 4],
                              "0.65": [0, 0, -10], "1.0": [0, 0, 0]}},
    }
    description = {"identifier": "geometry."+NAME, "texture_width": 128, "texture_height": 128,
                   "visible_bounds_width": 34, "visible_bounds_height": 26, "visible_bounds_offset": [0, 1, 0]}
    model = {"format_version": "1.12.0", "minecraft:geometry": [{"description": description, "bones": bones}]}
    clips = {"format_version": "1.8.0", "animations": {
        f"animation.{NAME}.swim": {"loop": True, "bones": swim},
        f"animation.{NAME}.bite": {"animation_length": 1.0, "bones": bite},
    }}
    (RP / "models/entity/el_gran_maja.geo.json").write_text(json.dumps(model, indent=2) + "\n")
    (RP / "animations/el_gran_maja.animation.json").write_text(json.dumps(clips, indent=2) + "\n")
    texture()


if __name__ == "__main__":
    generate()
