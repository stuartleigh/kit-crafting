# /// script
# dependencies = ["pillow"]
# ///
"""Build Hijacked BanBan's model and texture with uv run scripts/generate_hijacked_banban.py."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageDraw

RP = Path(__file__).resolve().parents[1] / "kit_of_kitten_rp"
# A box unwraps all four vertical faces side by side. The chest needs 40 pixels.
TILE = 64
ATLAS = TILE * 4
PALETTE = {
    "red": "#ce3036", "light": "#e44241", "shade": "#b42333", "lip": "#971e30",
    "horn": "#7e2730", "ridge": "#54202a", "tip": "#34141f", "socket": "#761729",
    "mouth": "#220f1c", "tooth": "#fff7dd", "eye": "#fffbf5", "rim": "#f1b3a3",
    "tongue": "#ec5264", "crease": "#ad283e", "throat": "#49132a", "chin": "#c62838",
}


def skin():
    rng = Random(412)
    atlas = Image.new("RGB", (ATLAS, ATLAS))
    for i, color in enumerate(PALETTE.values()):
        tile = Image.new("RGB", (TILE, TILE), color)
        base = tile.getpixel((0, 0))
        draw = ImageDraw.Draw(tile)
        for y in range(TILE):
            for x in range(TILE):
                tint = rng.randint(-3, 3)
                if i < 7:
                    tint += 8 - y // 4 + rng.randint(-5, 5)
                draw.point((x, y), tuple(c + tint for c in base))
        if i < 4:
            for _ in range(116):
                x, y = rng.randrange(TILE), rng.randrange(TILE)
                tint = rng.choice([-13, -8, 10, 16])
                draw.rectangle((x, y, x + rng.randint(1, 3), y + rng.randrange(2)),
                               tuple(c + tint for c in base))
        atlas.paste(tile, (i % 4 * TILE, i // 4 * TILE))
    atlas.save(RP / "textures/entity/kit_of_kitten_hijacked_banban.png")


def box(x, y, z, w, h, d, color="red", *, roll=0, pitch=0, yaw=0):
    slot = list(PALETTE).index(color)
    cube = {"origin": [round(x-w/2, 3), round(y, 3), round(z-d/2, 3)],
            "size": [w, h, d], "uv": [slot % 4 * TILE + 1, slot // 4 * TILE + 1]}
    if roll or pitch or yaw:
        cube.update(pivot=[x, round(y+h/2, 3), z], rotation=[pitch, yaw, roll])
    return cube


def face():
    head = [
        box(0, 30, 0.75, 8, 5, 5.5, "shade"),
        box(0, 30, -3, 7.5, 5, 2.1, "mouth"),
        box(0, 34.5, -0.5, 8, 4.5, 7.8),
        box(0, 39, -0.5, 7, 0.6, 6, "light"),
        box(0, 34.05, -3.6, 5, 0.5, 1.65),
        box(0, 33.44, -4.5, 1.6, 0.9, 1, "light"),
    ]
    jaw = [box(0, 29.2, -1.45, 8.3, 1.1, 7.4, "chin"),
           box(0, 30.3, -2.85, 7.6, 0.25, 4.2, "throat")]
    for s in (-1, 1):
        head.extend([
            box(s*3.9, 30.3, -3.1, 0.75, 4.2, 3.6),
            box(s*2.12, 33.87, -4.38, 3.48, 0.85, 1.1, "light", roll=-s*17),
        ])
        # Stepped eye sockets with a pale rim around each blank eye.
        for y, width, height in [(35.02, 1.92, 0.4), (35.42, 2.67, 1.9),
                                 (37.32, 2.15, 0.46), (37.78, 1.35, 0.25)]:
            x = s * (1.78 + (y-36.4)*0.14)
            head.extend([
                box(x, y-0.22, -4.52, width+0.62, height+0.42, round(0.5 + width*0.03, 3), "socket"),
                box(x, y-0.1, -4.78, width+0.25, height+0.21, round(0.32 + width*0.03, 3), "rim"),
                box(x, y, -4.95, width, height, 0.4, "eye"),
            ])
        # Each horn bends inward above a stack of ridges.
        for x, y, width, height, shade in [
            (2.92, 39, 2.3, 1, "horn"), (2.92, 40, 2.1, 0.38, "ridge"),
            (2.92, 40.38, 1.95, 1, "horn"), (2.85, 41.38, 1.76, 0.35, "ridge"),
            (2.72, 41.73, 1.53, 0.87, "horn"), (2.48, 42.6, 1.18, 0.8, "ridge"),
            (2.18, 43.4, 0.7, 0.6, "tip"),
        ]:
            head.append(box(s*x, y, -0.35, width, height, width, shade))

    # Staggered rows leave space for the tongue when the lower jaw lifts.
    for i in range(-3, 4):
        base = 33.55 + max(0, abs(i)-0.65)*0.31
        for j, w in enumerate([0.91, 0.66, 0.31]):
            head.append(box(i, base-(j+1)*0.36, -4.48, w, 0.36, 0.55, "tooth"))
    for x in (-3.03, -2.04, 1.05, 2.04, 3.03):
        for j, w in enumerate([0.85, 0.54, 0.24]):
            jaw.append(box(x, 30.45+j*0.31, -4.52, w, 0.31, 0.5, "tooth"))
    return head, jaw


def model():
    bones = []

    def bone(name, parent, pivot, cubes):
        entry = {"name": name, "pivot": pivot, "cubes": cubes}
        if parent:
            entry["parent"] = parent
        bones.append(entry)

    bone("torso", None, [0, 16, 0], [
        box(0, 14.6, 0, 8.8, 3.4, 5.8, "shade"),
        box(0, 18, 0, 8, 3.5, 5.6), box(0, 21.5, 0, 9.5, 2, 6),
        box(0, 23.5, 0, 11, 2, 6.7), box(0, 25.5, -0.25, 12.5, 3.5, 7.5),
        box(0, 29, 0, 11, 1.2, 6.5, "light"), box(0, 30.2, 0, 6.2, 2, 5.5, "shade"),
    ])
    head, jaw = face()
    bone("head", "torso", [0, 30, 0], head)
    bone("jaw", "head", [0, 30.8, -0.5], jaw)
    bone("tongue", "jaw", [-0.5, 31, -3.6], [
        box(-0.7, 30.62, -5.42, 1.75, 0.78, 3.76, "tongue", yaw=7),
        box(-0.7, 31.38, -5.42, 0.21, 0.08, 3.64, "crease", yaw=7),
    ])
    bone("tongue_tip", "tongue", [-0.93, 31, -7.1], [
        box(-1.22, 29.28, -7.58, 1.49, 2.25, 1.05, "tongue", roll=19, pitch=21),
        box(-1.71, 28.5, -8.18, 1.14, 1.22, 0.83, "tongue", roll=24, pitch=28),
    ])
    for side, s in (("left", 1), ("right", -1)):
        bone(side + "_leg", None, [s*2.8, 16, 0], [
            box(s*2.92, 8.3, 0, 3.15, 8.2, 3.9, roll=-s*3),
            box(s*3.12, 1.5, 0.15, 2.65, 7.3, 3.1, "shade"),
            box(s*3.25, 0, -0.9, 3.4, 2.2, 5.6, yaw=-s*12),
            box(s*3.85, 0.05, -3.44, 2.95, 1.55, 1.8, yaw=-s*12),
        ])
        bone(side + "_arm", "torso", [s*6.3, 28.2, 0], [
            box(s*6.55, 26.1, 0, 4.1, 4.2, 5.1, roll=-s*17),
            box(s*8, 21, 0, 3.55, 8.1, 4.3, roll=-s*23),
        ])
        bone(side + "_forearm", side + "_arm", [s*9.4, 21.7, 0], [
            box(s*9.5, 19.8, 0, 3.36, 2.7, 3.7, "shade"),
            box(s*10.16, 15, -0.38, 3.82, 6, 4.45, roll=-s*10, pitch=-7),
            box(s*10.78, 13.3, -0.86, 3.35, 2.5, 3.7, roll=-s*7),
        ])
    bone("left_hand", "left_forearm", [10.8, 14, -1], [
        box(11, 11.9, -1, 3.15, 2.35, 2.45),
        box(9.4, 11.65, -2, 0.87, 1.94, 1.05, "shade", roll=16),
        box(10.1, 10.48, -1, 0.77, 1.8, 1.35, roll=5),
        box(11.12, 10.12, -1, 0.86, 2.1, 1.43),
        box(12.18, 10.68, -1, 0.72, 1.67, 1.17, roll=-9),
    ])
    bone("right_hand", "right_forearm", [-10.8, 14, -1], [
        box(-10.8, 12.3, -1, 2.3, 1.8, 2.45, "shade"),
        box(-10.65, 10.8, -1.15, 1.13, 2, 1.41, "shade", roll=-12),
    ])
    desc = {"identifier": "geometry.kit_of_kitten.hijacked_banban",
            "texture_width": ATLAS, "texture_height": ATLAS, "visible_bounds_width": 5,
            "visible_bounds_height": 4, "visible_bounds_offset": [0, 1.4, 0]}
    return {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": bones}]}


if __name__ == "__main__":
    skin()
    path = RP / "models/entity/hijacked_banban.geo.json"
    path.write_text(json.dumps(model(), indent=2) + "\n")
