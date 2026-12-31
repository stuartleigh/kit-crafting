# /// script
# dependencies = ["pillow"]
# ///
"""Build Zolfius's segmented neck, skull and skin with uv run scripts/generate_zolfius.py."""
import json
from math import hypot
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

RP = Path(__file__).resolve().parents[1] / "kit_of_kitten_rp"
SIZE = 256
PIXELS = 5  # Pixels per model unit across the face.


def skin():
    rng = Random(384)
    atlas = Image.new("RGB", (SIZE, SIZE))
    # Small patches of blue-grey and lichen green break up the pale surface.
    patches = [[rng.randint(-8, 8) for _ in range(64)] for _ in range(64)]
    for y in range(SIZE):
        for x in range(SIZE):
            shade = patches[y//4][x//4] + rng.randint(-6, 6)
            if x < 90 and y < 90:
                shade += round(16 - 0.012*((x-41)**2 + (y-32)**2))
            atlas.putpixel((x, y), (110+shade, 139+shade, 140+shade))

    # Shade increasingly dark rings around the sockets and mouth. The ragged
    # edges share a single UV map across the skull's stepped front surfaces.
    for y in range(90):
        for x in range(90):
            dx = x - 44.5
            eye = hypot((abs(dx)-19)/13, (y-30 + dx*0.035)/12.2)
            mouth = hypot(dx/28, (y-67 + 3.2*abs(dx/27) + 0.003*dx**2)/15.4)
            nose = hypot((abs(dx)-abs(y-39)*0.165)/3.0, (y-45)/5.9)
            dist = min(eye, mouth, nose)
            if dist > 1.55:
                continue
            edge = dist + rng.uniform(-0.14, 0.14)
            if dist < 1:
                v = 4 + int(7*dist) + rng.randrange(4)
                if eye < 0.88 and y > 31:
                    v += int(17*(y-31)/11)
                atlas.putpixel((x, y), (v, v+1, v+5))
            elif edge < 1.36:
                blend = (max(0, edge-0.88)/0.48)**1.8
                color = atlas.getpixel((x, y))
                atlas.putpixel((x, y), tuple(int(10 + (c-10)*blend) for c in color))
    draw = ImageDraw.Draw(atlas)
    for x, y in [(26, 30), (64, 29)]:
        draw.arc((x-11, y-10, x+11, y+10), 18, 111, fill="#424953")
        draw.rectangle((x+5, y+3, x+7, y+4), "#80898b")
        draw.point((x+6, y+3), "#d9e5e2")
        draw.point((x+3, y+6), "#565b60")
    draw.line([(53, 76), (58, 74), (63, 71)], fill="#333943")
    draw.line([(60, 72), (62, 71)], fill="#899394")
    atlas.save(RP / "textures/entity/kit_of_kitten_zolfius.png")


def box(x, y, z, w, h, d, uv):
    return {"origin": [round(x-w/2, 3), y, round(z-d/2, 3)], "size": [w, h, d], "uv": uv}


def skull():
    head, jaw = [], []
    # Keep the sockets and mouth on a continuous front plane. Only the
    # temples and back step away from it, so side lighting cannot stripe the eyes.
    for y, h, radius, flat, depth in [
        (46, 1, 4, 3, 4), (47, 1, 6, 4, 6), (48, 2, 7, 6, 8),
        (50, 2, 8, 7, 8), (52, 6, 9, 7, 8), (58, 2, 8, 7, 8),
        (60, 2, 7, 7, 8), (62, 1, 6, 4, 6), (63, 1, 4, 3, 4),
    ]:
        # Narrow the back of the skull in two stages.
        back = max(2, depth-3)
        strips = [(0, flat*2, -depth, back)]
        if depth > back:
            strips.extend([(0, flat*2-2, back, depth-1), (0, flat*2-4, depth-1, depth)])
        for edge in range(flat, radius):
            half = max(1, depth - (edge-flat+1)*2)
            strips.append((edge+0.5, 1, -half, min(half, back-1)))
        for x, w, z0, z1 in strips:
            d = z1-z0
            for center in ([x, -x] if x else [0]):
                uv = {side: {"uv": [126+y, 24+radius], "uv_size": [width*2, height*2]}
                      for side, width, height in [("south", w, h), ("east", d, h), ("west", d, h),
                                                  ("up", w, d), ("down", w, d)]}
                if z0 < 0:
                    uv["north"] = {"uv": [int((9+center-w/2)*PIXELS), (64-y-h)*PIXELS],
                                   "uv_size": [w*PIXELS, h*PIXELS]}
                else:
                    uv["north"] = uv["south"]
                (jaw if y < 52 else head).append(box(center, y, (z0+z1)/2, w, h, d, uv))
    return head, jaw


def model():
    bones = []
    parent = None
    for i, (name, width) in enumerate([("base", 3.6), ("lower", 4.2), ("upper", 4.8), ("nape", 5.4)]):
        y = 12*i
        cubes = [box(0, y-1 if i else 0, 0, width, 19 if i == 3 else 13.5, width, [110+i*30, 120])]
        if not i:
            cubes = [box(0, 0, 0, 2.6, 2, 2.6, [112, 160]), box(0, 2, 0, width, 11.5, width, [110, 120])]
        bone = {"name": name, "pivot": [0, y, 0], "cubes": cubes}
        if parent:
            bone["parent"] = parent
        bones.append(bone)
        parent = name

    head, jaw = skull()
    bones.extend([
        {"name": "head", "parent": "nape", "pivot": [0, 55, 0], "cubes": head},
        {"name": "jaw", "parent": "head", "pivot": [0, 52, 0], "cubes": jaw},
    ])
    desc = {"identifier": "geometry.kit_of_kitten.zolfius",
            "texture_width": SIZE, "texture_height": SIZE,
            "visible_bounds_width": 8, "visible_bounds_height": 6, "visible_bounds_offset": [0, 2, 0]}
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": bones}]}


if __name__ == "__main__":
    skin()
    path = RP / "models/entity/zolfius.geo.json"
    path.write_text(json.dumps(model(), indent=2) + "\n")
