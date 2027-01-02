"""Build Copperback's Bedrock rig and a pixel atlas. Run with uv run --with pillow."""
import json
from pathlib import Path
from random import Random

from PIL import Image

RP = Path(__file__).resolve().parents[1] / "pit_crew_rp"
PALETTE = {
    "boot": "192332", "steel": "486074", "mask": "102634", "eye": "69ffe1",
    "shell": "309452", "lime": "92d641", "jade": "18624b", "leaf": "62bd44",
    "rim": "ffbd21", "gold": "ed8918", "light": "fff5af", "white": "ffffff",
    "copper": "c95a32", "strap": "6e3929", "wood": "aa5d30", "iron": "b1ced7",
}
bones = []


def bone(name, parent, pivot, cubes):
    entry = dict(name=name, pivot=pivot, cubes=[])
    if parent:
        entry["parent"] = parent
    for colour, x, y, z, w, h, d in cubes:
        i = list(PALETTE).index(colour)
        entry["cubes"].append(dict(origin=[x-w/2, y, z-d/2], size=[w, h, d],
                                   uv=[i % 4 * 48, i // 4 * 32]))
    bones.append(entry)


bone("root", None, [0, 0, 0], [])
bone("shell", "root", [0, 6, 0], [
    ("jade", 0, 4, 1, 10, 5.9, 10), ("shell", 0, 7, 0, 9, 8, 8),
    ("leaf", 0, 9, -4, 7, 6, 1), ("lime", 0, 12, -4.25, 5, 2, 1),
    ("boot", 0, 7, 0, 11, 2, 11), ("gold", 0, 7, -5.5, 4, 2, 1),
    ("copper", 0, 14, 0, 10, 2, 10), ("rim", 0, 14, -5, 4, 1, 1),
] + [(c, s*3, y, z, 2 if c == "strap" else 1.95 if c == "gold" else 1.9, h, 1) for s in (-1, 1) for c, y, z, h in [
    ("strap", 9, -4.6, 5), ("gold", 10, -4.85, 4), ("light", 11, -5, 1)]])
bone("pack", "shell", [0, 12, 5], [
    ("boot", 0, 6.05, 7.5, 11, 9.9, 5), ("wood", 0, 7, 8, 9, 8, 5),
    ("copper", 0, 12, 8, 11.2, 3, 6), ("strap", 0, 11, 10.5, 11, 1, 1),
    ("rim", 0, 10, 11, 3, 3, 1), ("boot", 0, 11, 11.5, 1, 1, 1),
] + [("steel", s*4, 6, 10.85, 1, 10, 1) for s in (-1, 1)])
bone("head", "shell", [0, 16, -1], [
    ("leaf", 0, 16, -1, 12, 6.5, 10), ("jade", 0, 17, -6, 11.9, 5, 2),
    ("mask", 0, 17, -6.5, 10, 5, 2),
    ("gold", 0, 22, -1, 16, 1, 14), ("rim", 0, 23, -1, 14, 3, 12),
    ("gold", 0, 26, -1, 12, 1, 10), ("rim", 0, 26, -1, 4, 2, 10),
    ("steel", 0, 23, -7, 5, 5, 2), ("light", 0, 24, -8.5, 3, 3, 1),
    ("white", -0.5, 25, -9, 2, 2, 1),
] + [(c, x*s, y, z, w, h, d) for s in (-1, 1) for c, x, y, z, w, h, d in [
    ("lime", 5, 16, -6, 2.1, 2, 3.2), ("jade", 3, 15, -7, 2, 3, 2),
    ("lime", 2, 15, -7.5, 2, 1, 2), ("gold", 5, 23, -7, 1, 3, 1),
    ("jade", 5, 26, 2, 1, 3, 1), ("jade", 6, 28, 2, 2, 1, 1),
    ("lime", 7, 29, 2, 2, 2, 2)]])
bone("eyes", "head", [0, 19.5, -8], [
    (c, s*x, y, z, w, h, 1) for s in (-1, 1) for c, x, y, z, w, h in [
        ("eye", 3, 18, -7.5, 2, 3), ("white", 2.5, 20, -7.75, 1, 1)]])
for s, arm, side in [(1, "pick_arm", "r"), (-1, "free_arm", "l")]:
    x = 7.5 if s == 1 else -7
    bone(arm, "shell", [x, 14, 0], [
        ("shell", x, 8, 0, 3, 6, 3.5), ("leaf", x, 11, 0, 4, 3.9, 5),
        ("lime", x, 13, -2.5, 2, 1, 1), ("copper", x, 9, 0, 4, 2, 4),
        ("boot", x, 6, -1, 4.1, 3, 5), ("steel", x, 7, -3, 3.8, 1, 2)])
    for end, z in [("front", -3.5), ("back", 4.5)]:
        bone(end+"_"+side, "root", [s*3.5, 5, z], [
            ("jade", s*3.5, 1.1, z, 3.8, 4.9, 4), ("shell", s*4, 1, z, 5, 3, 5),
            ("lime", s*4, 2, z-2.5, 3, 1, 1), ("boot", s*4, 0, z, 5, 1, 5)])
bone("pick", "pick_arm", [8.5, 7, -1], [
    ("wood", 8.5, 6.5, -6, 1.9, 2, 16), ("strap", 8.5, 6.1, 2, 2.1, 2.8, 2),
    ("steel", 8.5, 4, -13, 2.8, 7, 2), ("iron", 8.5, 5, -14, 3, 5, 2),
    ("rim", 8.5, 6, -12.1, 4, 3, 2),
] + [(colour, 8.5, y if s == 1 else 15-y-h, z, 2, h, d) for s in (-1, 1)
     for colour, y, z, h, d in [("iron", 10, -12, 2, 3.9), ("iron", 12, -10, 1, 3),
                               ("white", 13, -8.5, 1, 2)]])

desc = dict(identifier="geometry.pit_crew.copperback", texture_width=256, texture_height=128,
            visible_bounds_width=4, visible_bounds_height=4, visible_bounds_offset=[0, 1, 0])
model = {"format_version": "1.12.0", "minecraft:geometry": [dict(description=desc, bones=bones)]}
(RP/"models/entity/copperback.geo.json").write_text(json.dumps(model, indent=2)+"\n")
atlas = Image.new("RGB", (256, 128))
rng = Random(781)
for i, (material, rgb) in enumerate(PALETTE.items()):
    for y in range(32):
        for x in range(48):
            shade = rng.choice([-14, -7, -4, 0, 0, 2, 4, 10]) if material not in ("eye", "white", "mask") else 0
            atlas.putpixel((48*(i % 4)+x, 32*(i//4)+y),
                           tuple(min(255, max(0, c+shade)) for c in bytes.fromhex(rgb)))
atlas.save(RP/"textures/entity/copperback.png")
