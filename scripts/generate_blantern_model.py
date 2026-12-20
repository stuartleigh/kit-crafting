# /// script
# dependencies = ["pillow"]
# ///
"""Build the Blantern's orange wings, swinging lamps and blue jaws.

Run with uv run scripts/generate_blantern_model.py. The generated assets ship
in the resource pack, so releases do not need Pillow.
"""
import json
from math import atan2, degrees, hypot
from pathlib import Path

from PIL import Image

RP = Path(__file__).resolve().parents[1] / "horror_kids_rp"
# Shadow, midtone, highlight, and emissive material alpha (lower is brighter).
PALETTE = {
    "fang": ("a3d4ff", "e2f6ff", "ffffff", 210),
    "brass": ("8c3813", "dc6912", "ffa52e", 255),
    "light": ("ffa91b", "ffe548", "fffaaa", 15),
    "glint": ("ffd849", "fffbb8", "fffef6", 8),
    "blue": ("153bb1", "2c5ff6", "629eff", 245),
    "indigo": ("17257a", "2249d4", "4177ff", 255),
    "tongue": ("255fff", "418aff", "87c9ff", 150),
    "throat": ("060b31", "0b164e", "12236a", 255),
    "rim": ("aa3d0b", "f47a0e", "ffb12e", 230),
    "charge": ("781abb", "ba39ff", "ec88ff", 12),
    "spark": ("ed97ff", "facbff", "ffffff", 6),
}


def texture():
    atlas = Image.new("RGBA", (128, 256))
    for i, (shadow, mid, shine, alpha) in enumerate(PALETTE.values()):
        colors = [(*bytes.fromhex(hex_color), alpha) for hex_color in (shadow, mid, shine)]
        for y in range(32):
            for x in range(64):
                # Small flecks and broken bands of colour along the frame.
                fleck = (x * 17 + y * 29 + x * y) % 53
                tone = 2 if fleck < 3 else 0 if fleck > 50 else 1
                atlas.putpixel((i % 2 * 64 + x, i // 2 * 32 + y), colors[tone])
    # Both wings share a continuous panel. Light falls off in stepped bands
    # from each lamp to a deep burnt orange at the base.
    ramp = ["c44a0f", "dd5910", "ed6a13", "fb8018", "ff9421", "ffab2a", "ffbe39"]
    for y in range(48):
        for x in range(32):
            distance = hypot(x - 22, y - 16)
            band = max(0, 6 - int(distance / 4))
            if (x + 2*y) % 29 == 0 and band > 0:
                band -= 1
            atlas.putpixel((x, 192 + y), (*bytes.fromhex(ramp[band]), 225 - 15*band))
    atlas.save(RP / "textures/entity/blantern.png")


def panel(side):
    # Trace the inside of the arch in horizontal slices. The outer rails cover
    # the stepped edges. Keep the centre seam on the wing's rotation axis.
    rows = [(2, 3, 0, 5), (3, 4, 0, 9), (4, 5, 0, 11), (5, 7, 0, 13),
            (7, 9, 0, 14), (9, 14, 0, 15), (14, 16, 5, 15),
            (16, 19, 7, 15), (19, 21, 7, 14), (21, 22, 8, 13), (22, 23, 9, 13)]
    pieces = []
    for bottom, top, left, right in rows:
        u = 2 * (left if side < 0 else right)
        v = 192 + 2 * (24 - top)
        width = -side * 2 * (right - left)
        height = 2 * (top - bottom)
        uv = {face: {"uv": [0, 224], "uv_size": [2, 2]}
              for face in ("east", "west", "up", "down")}
        uv["north"] = {"uv": [u, v], "uv_size": [width, height]}
        uv["south"] = {"uv": [u + width, v], "uv_size": [-width, height]}
        pieces.append({"origin": [left if side > 0 else -right, bottom, -0.75],
                       "size": [right - left, top - bottom, 1.5], "uv": uv})
    return pieces


def box(x, y, z, w, h, d, material, angle=0):
    """Place a cube by its centre, in sixteenths of a block."""
    i = list(PALETTE).index(material)
    assert 2 * (w + d) <= 64 and h + d <= 32
    cube = {"origin": [round(x-w/2, 3), round(y-h/2, 3), round(z-d/2, 3)],
            "size": [w, h, d], "uv": [i % 2 * 64, i // 2 * 32]}
    if angle:
        cube.update(pivot=[x, y, z], rotation=[0, 0, round(angle, 3)])
    return cube


def arch(side):
    # Each half starts at the upper lip and rejoins below the jaw.
    path = [(4, 13), (6.5, 16), (7.5, 21), (10, 23), (12.5, 23), (15, 18),
            (15, 10), (13, 5), (9, 3), (4, 2), (0, 2)]
    frame = panel(side)
    for i, ((x, y), (u, v)) in enumerate(zip(path, path[1:])):
        # Alternate depths to keep overlapping joints from flickering.
        length = round(hypot(u-x, v-y) + (0 if u == 0 else 1), 3)
        frame.append(box(side*(x+u)/2, (y+v)/2, 0, length, 2, 2.5 + (i % 2)*0.25,
                         "rim", side * degrees(atan2(v-y, u-x))))
    for x, y in [(11, 23), (15, 13)]:
        frame.append(box(side*x, y, 0, 2.5, 2.5, 3, "brass"))
        frame.append(box(side*x, y, 0, 1, 1, 3.5, "light"))
    return frame


def generate():
    face = [
        box(0, 10, 0, 11, 10, 4, "rim"),
        box(0, 2, 0, 3, 2.25, 3.5, "brass"),
        box(0, 2, 0, 1, 1, 3.75, "light"),
        box(0, 9.5, -2.25, 11, 8, 2, "throat"),
        box(0, 13.5, -3, 12, 2, 5, "blue"),
        box(0, 14.75, -3, 9, 0.5, 4, "tongue"),
    ]
    jaw = [
        box(0, 7, -3.5, 10.8, 2, 5, "blue"),
        box(0, 5.5, -3.5, 8, 1, 4, "indigo"),
        box(0, 8.5, -4, 5, 1, 2.5, "tongue"),
    ]
    for side in (-1, 1):
        face.append(box(side*5.75, 10, -2.5, 1.5, 6, 3.5, "indigo"))
        face.append(box(side*6, 12.5, -3, 3, 1.5, 4.5, "blue", side*20))
        # The long upper canines interlock with smaller teeth on the lower jaw.
        face.append(box(side*4, 11.25, -4.5, 1.5, 2.5, 1.5, "fang"))
        face.append(box(side*1.5, 11.75, -4.5, 1.5, 1.5, 1.5, "fang"))
        jaw.append(box(side*3.25, 8.75, -5, 1.5, 1.5, 1.5, "fang"))
    # fire_at_target uses a world-space offset. When fully open, pull the lips
    # back to the centreline and aim around the shot origin, 9.5/16 blocks up.
    mouth = [0, 9.5, -5.5]
    bones = [{"name": "aim", "pivot": [0, mouth[1], 0]},
             {"name": "body", "parent": "aim", "pivot": mouth, "cubes": face},
             {"name": "jaw", "parent": "body", "pivot": [0, 8, -1], "cubes": jaw},
             {"name": "charge", "parent": "body", "pivot": mouth, "cubes": [
                 box(*mouth, 3, 2, 2, "charge"),
                 box(*mouth, 2, 3, 2.25, "charge"),
                 box(*mouth, 1.5, 1.5, 2.5, "spark"),
             ]}]
    motion = {
        "aim": {"rotation": ["query.target_x_rotation * variable.blantern_open",
                             "query.target_y_rotation * variable.blantern_open", 0]},
        "body": {"position": [0, "(1 - variable.blantern_open) * 0.8 * math.sin(query.life_time * 150)",
                              f"{-mouth[2]} * variable.blantern_open"],
                 "rotation": [0, 0, "3 * math.sin(query.life_time * 75)"]},
        "jaw": {"rotation": ["4 + 28 * variable.blantern_open", 0, 0]},
        "charge": {"scale": "variable.blantern_charge < 1 ? variable.blantern_charge : 0"},
    }
    for side, name in [(-1, "right"), (1, "left")]:
        wing = f"arch_{name}"
        lamp = f"lamp_{name}"
        bones.append({"name": wing, "parent": "body", "pivot": [0, 12, 0],
                      "cubes": arch(side)})
        x = side * 11
        bones.append({"name": lamp, "parent": wing, "pivot": [x, 22, 0], "cubes": [
            box(x, 20.5, 0, 1, 4, 2.5, "brass"),
            box(x, 18.5, 0, 3.5, 1, 4, "brass"),
            box(x, 16, 0, 3, 4, 4, "light"),
            box(x, 16.5, 0, 1, 2, 4.25, "glint"),
            box(x, 13.75, 0, 3.5, 0.5, 4, "brass"),
        ]})
        motion[wing] = {"rotation": [0, f"{side} * (10 + 13 * math.sin(query.life_time * 210))", 0]}
        motion[lamp] = {"rotation": [0, 0, f"{side * 6} * math.sin(query.life_time * 150 - 30)"]}
    description = {"identifier": "geometry.horror_kids.blantern", "texture_width": 128,
                   "texture_height": 256, "visible_bounds_width": 4,
                   "visible_bounds_height": 3.5, "visible_bounds_offset": [0, 0.8, 0]}
    model = {"format_version": "1.12.0", "minecraft:geometry": [{"description": description, "bones": bones}]}
    animation = {"format_version": "1.8.0", "animations": {
        "animation.horror_kids.blantern.hover": {"loop": True, "bones": motion}}}
    (RP / "models/entity/blantern.geo.json").write_text(json.dumps(model, indent=2) + "\n")
    (RP / "animations/blantern.animation.json").write_text(json.dumps(animation, indent=2) + "\n")
    texture()


if __name__ == "__main__":
    generate()
