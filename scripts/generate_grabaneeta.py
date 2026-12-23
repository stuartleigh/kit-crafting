# /// script
# dependencies = ["pillow"]
# ///
"""Build Grabaneeta Fabaneeta's mesh, swimming motion and red chain textures."""
import json
from math import atan2, cos, degrees, hypot, sin
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

RP = Path(__file__).resolve().parents[1] / "sea_horror_kids_rp"
MOB = "grabaneeta_fabaneeta"
# Each strip is 128 by 51. Low alpha makes eyes and chain highlights emissive.
COLORS = {
    "skin": ("24171d", "372326", "523127", 255),
    "ridge": ("623421", "925321", "bb712c", 255),
    "gold": ("955025", "d98b33", "fab957", 240),
    "black": ("080610", "0e0912", "150e17", 255),
    "eye": ("ff721a", "ffbc29", "ffea61", 12),
    "fire": ("fff28c", "ffffc7", "ffffff", 5),
    "iron": ("790622", "ba0a27", "e82025", 156),
    "red": ("c40c23", "ff2324", "ff6950", 75),
    "fin": ("160f1c", "241720", "3d2326", 255),
    "belly": ("402324", "623622", "7b4628", 255),
}


def textures():
    atlas = Image.new("RGBA", (128, 512))
    rng = Random(73)
    for i, (name, (*colors, alpha)) in enumerate(COLORS.items()):
        palette = [(*bytes.fromhex(c), alpha) for c in colors]
        for y in range(51):
            for x in range(128):
                tone = rng.choice([0, 1, 1, 1, 1, 1, 1, 2])
                if name in ("fin", "skin") and (y + x // 3) % 6 == 0:
                    tone = 0
                if name in ("red", "iron") and y % 4 == 0:
                    tone = 2
                atlas.putpixel((x, 51*i+y), palette[tone])
    atlas.save(RP / f"textures/entity/{MOB}.png")

    # Matching hollow links for the tether and loops around a captive.
    link = Image.new("RGBA", (16, 12))
    draw = ImageDraw.Draw(link)
    draw.rounded_rectangle((0, 0, 15, 11), 4, outline="#650515", width=4)
    draw.rounded_rectangle((1, 1, 14, 10), 3, outline="#f31923", width=2)
    draw.line((4, 1, 11, 1), "#ff8472")
    draw.rectangle((0, 5, 4, 6), "#ff4534")
    draw.rectangle((11, 5, 15, 6), "#ff4534")
    link.save(RP / "textures/particle/sea_horror_red_link.png")


def box(x, y, z, w, h, d, material, yaw=0):
    """Box centred in sixteenths of a block. The face points along -Z."""
    assert 2*(w+d) <= 128 and h+d <= 51
    cube = {"origin": [round(x-w/2, 3), round(y-h/2, 3), round(z-d/2, 3)],
            "size": [w, h, d], "uv": [0, 51*list(COLORS).index(material)]}
    if yaw:
        cube.update(pivot=[round(x, 3), y, round(z, 3)], rotation=[0, round(yaw, 2), 0])
    return cube


def chain(x, z, u, v, y, count):
    """Alternate open rectangular rings and edge-on connecting links along a fin."""
    dx, dz = (u-x)/count, (v-z)/count
    size = hypot(dx, dz)
    angle = atan2(-dz, dx)
    for i in range(count):
        cx, cz = x+(i+0.5)*dx, z+(i+0.5)*dz
        if i % 2:
            yield box(cx, y, cz, round(size+2.6, 2), 2.6, 1.6, "iron", degrees(angle))
            continue
        for s in (-1, 1):
            yield box(cx+s*1.55*sin(angle), y, cz+s*1.55*cos(angle),
                      round(size+1, 2), 1.35, 1.25, "red" if s > 0 else "iron", degrees(angle))
            yield box(cx+s*dx/2, y, cz+s*dz/2, 1.25, 1.4, 3, "red", degrees(angle))


def head():
    # A single unbroken snout below the eyes. No jaw or mouth seam.
    parts = [
        box(0, 10, 4, 18, 16, 34, "skin"),
        box(0, 10, -13, 15, 14, 4, "ridge"),
        box(0, 18, 4, 13, 3, 30, "ridge"),
        box(0, 2, 5, 13, 3, 30, "belly"),
        box(0, 19.6, 7, 6, 1, 22, "gold"),
        box(0, 10, 2, 21, 17, 4, "iron"),
    ]
    for s in (-1, 1):
        parts += [
            box(s*4.5, 12, -15, 7, 10, 2, "black"),
            box(s*4.5, 12, -16, 5, 8, 1.5, "eye"),
            box(s*4.5, 12, -16.8, 1.3, 6, 1, "black"),
            box(s*6, 14, -16.7, 1, 2, 1, "fire"),
            box(s*9, 10, 6, 3, 10, 26, "ridge"),
            box(s*9, 15, -6, 2, 2, 10, "gold"),
            box(s*10.8, 10, 2, 2, 18, 3, "iron"),
            box(s*11, 10, 2, 2.5, 5, 6, "red"),
        ]
    for y in (20.8, -0.5):
        parts.extend(chain(-10, -1, 10, 5, y, 5))
    return parts


def body(i):
    z = 30 + i*16
    w = [27, 32, 28, 19][i]
    h = [17, 18, 15, 12][i]
    parts = [
        box(0, 10, z, w, h-5, 21, "skin"),
        box(0, 10, z, w-7, h, 22, "skin"),
        box(0, 10-h/2, z, w-10, 2, 20, "belly"),
        box(0, 9-h/2, z, 3, 1, 15, "ridge"),
        box(0, 10+h/2, z, 4, 3, 16, "ridge"),
    ]
    for s in (-1, 1):
        parts += [
            box(s*w/2, 10, z, 3, 6, 20, "ridge"),
            box(s*(w/2-4), 10+h/2, z, 3, 2, 18, "gold"),
            box(s*(w/2-5), 10-h/2, z, 2, 2.5, 18, "ridge"),
        ]
    if i == 3:
        for y in (17.8, 2.2):
            parts.extend(chain(-10, z-6, 10, z+6, y, 5))
            parts.extend(chain(-10, z+6, 10, z-6, y+0.5, 5))
        for s in (-1, 1):
            for end in (-6, 6):
                parts.append(box(s*10.6, 10, z+end, 3, 16, 3, "iron"))
    return parts


def fluke(side):
    # Three broad lobes radiate from the narrow tail stock. Each has its
    # own hinge so the chains stay on its surface as it flexes.
    pieces = []
    length = 38 if side else 46
    for i, width in enumerate([12, 20, 24, 18, 10]):
        depth = length / 5
        z = 85 + (i+0.5)*depth
        pieces.append(box(0, 10, z, width, 3.8-i*0.2, depth+0.6, "fin"))
        for s in (-1, 1):
            pieces.append(box(s*width/2, 10, z, 3, 4.2-i*0.2, depth+1, "ridge"))
    pieces.append(box(0, 10, 85+length, 11, 3, 3, "gold"))
    for y in (12.6, 7.4):
        pieces.extend(chain(-7, 93, 8, 81+length, y, 7))
        pieces.extend(chain(7, 93, -8, 81+length, y+0.55, 7))
    return pieces


def generate():
    bones = [{"name": "head", "pivot": [0, 10, 0], "cubes": head()}]
    swim = {"head": {"rotation": ["variable.pitch", 0, "3 * math.sin(variable.wave)"]}}
    parent = "head"
    for i in range(4):
        name = f"body_{i}"
        bones.append({"name": name, "parent": parent, "pivot": [0, 10, 22+16*i], "cubes": body(i)})
        swim[name] = {"rotation": [f"5 * math.sin(variable.wave - {i*48})",
                                   f"8 * math.sin(variable.wave - {i*48+70})", 0]}
        parent = name
    for s, name in [(-1, "left_fin"), (0, "tail"), (1, "right_fin")]:
        bones.append({"name": name, "parent": parent, "pivot": [0, 10, 85], "cubes": fluke(s)})
        swim[name] = {"rotation": [f"12 * math.sin(variable.wave - {205+40*s})",
                                   f"{s*54} + {s*6} * math.sin(variable.wave)", 0]}
    desc = {"identifier": f"geometry.sea_horror_kids.{MOB}", "texture_width": 128,
            "texture_height": 512, "visible_bounds_width": 18, "visible_bounds_height": 15,
            "visible_bounds_offset": [0, 0.6, 0]}
    model = {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": bones}]}
    clip = {"format_version": "1.8.0", "animations": {
        f"animation.sea_horror_kids.{MOB}.swim": {"loop": True, "bones": swim}}}
    (RP / f"models/entity/{MOB}.geo.json").write_text(json.dumps(model, indent=2) + "\n")
    (RP / f"animations/{MOB}.animation.json").write_text(json.dumps(clip, indent=2) + "\n")
    textures()


if __name__ == "__main__":
    generate()
