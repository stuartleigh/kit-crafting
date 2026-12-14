# /// script
# dependencies = ["pillow"]
# ///
"""Rebuild Yarnaby's articulated model and pixel atlas with uv run."""
import json
import math
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {
    "red": "#df3b27", "orange": "#ff7925", "gold": "#ffbc32", "green": "#7ebc55",
    "teal": "#19af9c", "blue": "#3874ce", "violet": "#8050b4", "pink": "#ed4490",
    "fur": "#c86a31", "mask": "#f49443", "paw": "#f8b95c", "claw": "#fff1c9",
    "throat": "#180d21", "gum": "#852440",
}


def texture():
    rng = Random(721)
    atlas = Image.new("RGB", (256, 256))
    # Diagonal plies and a narrow shadow along each twist in the wool.
    for slot, color in enumerate(COLORS.values()):
        rgb = ImageColor.getrgb(color)
        for x in range(64):
            for y in range(64):
                shade = rng.randrange(-7, 8)
                if slot < 8:
                    shade += (-30, -12, 6, 22, 13, 0)[(y + x // 2) % 6]
                    # The long coat strands use the lower strip of each swatch.
                    # Shade the edges and pick out the twist of the yarn.
                    if y >= 32:
                        shade = (-57, -32, -8, 10, 8, -4, -22, -47)[y % 8]
                        shade += (-16, -8, 1, 10, 13, 0)[(x + y // 2) % 6]
                        shade += rng.randrange(-6, 7)
                elif slot == 8:
                    shade += (x % 3 - 1) * 8
                atlas.putpixel((slot % 4 * 64 + x, slot // 4 * 64 + y),
                               tuple(min(255, max(0, c + shade)) for c in rgb))

    # Paint the seam, smile, eyes and tiny teeth directly on two matching panels.
    face = Image.new("RGB", (112, 96))
    for x in range(112):
        for y in range(96):
            shade = int(18 - ((x-56)**2 + (y-34)**2) / 110) + rng.randrange(-5, 6)
            face.putpixel((x,y), (min(255,237+shade), 130+shade, 54+shade))
    draw = ImageDraw.Draw(face)
    for x in (27, 84):
        draw.ellipse((x-23, 10, x+23, 58), fill="#a64a2d")
        draw.ellipse((x-22, 8, x+22, 55), fill="#fff2d6")
        draw.ellipse((x-19, 9, x+19, 50), fill="#100d17")
        draw.ellipse((x-16, 11, x+16, 43), fill="#070710")
        draw.rectangle((x-6, 19, x-3, 22), fill="#ffffff")
    draw.line([(2,55),(10,65),(25,73),(39,77),(56,79),(75,76),(92,70),(105,62),(109,55)],
              fill="#783025", width=3)
    for x, y, h in [(34,75,14), (69,77,12), (91,70,9)]:
        draw.polygon([(x-6,y),(x+5,y),(x+1,y-h)], fill="#ffedc8")
    draw.line((55,0,55,95), fill="#9b4c27")
    draw.line((56,0,56,95), fill="#ffc978")
    atlas.paste(face, (144, 160))
    atlas.save(RP / "textures/entity/yarnaby.png")


def box(x, y, z, w, h, d, color, *, front=None):
    slot = list(COLORS).index(color)
    uv = [64*(slot % 4), 64*(slot // 4)]
    cube = {"origin": [round(x-w/2,3), y, round(z-d/2,3)], "size": [w,h,d], "uv": uv}
    if front is not None:
        cube["uv"] = {side: {"uv": uv, "uv_size": [6,10]}
                      for side in ("up","down","south","east","west")}
        cube["uv"]["north"] = {"uv": [front,160], "uv_size": [56,96]}
    return cube


def mane():
    # Two offset rings of tufts. The rear strands bend away from the face.
    colors = ("pink","violet","blue","teal","green","gold","orange","red")
    rng = Random(52)
    pieces = []
    for layer in (0,1):
        for i in range(24):
            angle = i*15 + layer*7.5
            length = rng.choice([6,7,8]) if layer else rng.choice([5,6])
            if 135 <= angle <= 225:
                length = min(length, 5)
            wool = colors[i//3]
            z = -11.4 + layer*3.6
            strand = box(0, 19, z, 3 if layer else 2.5, length, 3, wool)
            strand.update(pivot=[0,13,z], rotation=[0,0,angle])
            pieces.append(strand)
            if not layer:
                tip = box(.45, 18.6+length, z-.6, 1.7, 1.7, 2, wool)
                tip.update(pivot=[0,13,z], rotation=[0,0,angle])
                pieces.append(tip)
    return pieces


def lock(root, end, width, wool):
    """A tuft directed along its local Z axis from the root to the loose end."""
    dx, dy, dz = (b - a for a, b in zip(root, end))
    length = math.dist(root, end)
    pitch = math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    yaw = math.degrees(math.atan2(dx, dz))
    slot = list(COLORS).index(wool)
    uv = [64 * (slot % 4), 64 * (slot // 4) + 32]
    long_side = [min(60, round(length * 3)), 8]
    return {
        "origin": [round(root[0] - width/2, 3), round(root[1] - width/2, 3), root[2]],
        "size": [width, width, round(length, 3)],
        "pivot": list(root),
        "rotation": [round(pitch, 2), round(yaw, 2), 0],
        "uv": {face: {"uv": uv, "uv_size": [8, 8] if face in ("north", "south") else long_side}
               for face in ("north", "south", "west", "east", "up", "down")},
    }


def coat(row):
    """Overlapping arcs of wool from the spine down both flanks to the belly."""
    rng = Random(820 + row)
    # Drape the shoulders over the middle row and curl the last row over the rump.
    start, finish, radius, drop = [(-8, 2, 11, 1.6), (-2, 9, 10, 2.4),
                                   (5, 15, 8.2, 4.6)][row]
    colors = ("red", "orange", "gold", "green", "green", "teal",
              "teal", "blue", "blue", "violet", "violet")
    tufts = []
    for i in range(-10, 11):
        angle = math.radians(14 * i + row * 4 + rng.uniform(-3, 3))
        sx, sy = math.sin(angle), math.cos(angle)
        r = radius + rng.uniform(-.5, .6)
        x = round(r * sx, 2)
        y = round(11.8 + (r if sy > 0 else 7.6) * sy, 2)
        z = round(finish + rng.uniform(-1.4, 1.1), 2)
        root = (round(x * .86, 2), round(y + .25, 2), start)
        bend = (x, round(max(4.8, y - drop * .45), 2), z)
        tip = (round(x * (.81 if row == 2 else 1.05), 2),
               round(max(3.9, y - drop + rng.uniform(-.7, .7)), 2), round(z + 2.4, 2))
        wool = colors[abs(i)]
        tufts.append(lock(root, bend, 2.8 if row != 2 else 2.45, wool))
        tufts.append(lock((x, bend[1], round(z-.65, 2)), tip, 1.75, wool))
        # Loose ends sweep across the thicker locks, breaking up the bands.
        if 2 <= abs(i) <= 9:
            outer = (round(x + 1.85*sx, 2), round(y + 1.85*sy - 1, 2),
                     round(z + rng.uniform(-1, 1), 2))
            tufts.append(lock((x, y, start+1), outer, 1.35, wool))
    if row == 2:
        # Cover the rounded back under the tail with hanging fringe.
        for i in range(-3, 4):
            x = i * 1.65
            end = (x * 1.1, 4.2 + (i % 2), 15.8)
            tufts.append(lock((x, 13, 13), end, 2, "blue"))
            tufts.append(lock((x, 15, 13.5), (x, 8 + (i % 3), 16.4), 1.85, "teal"))
    return tufts


def model():
    bones = []

    def bone(name, parent, pivot, *parts):
        entry = {"name": name, "pivot": pivot, "cubes": list(parts)}
        if parent:
            entry["parent"] = parent
        bones.append(entry)
        return entry["cubes"]

    bone("body", None, [0,9,0],
         box(0,5,2,13,7,20,"blue"), box(0,10,1,14,6,19,"teal"),
         box(0,14,0,11,4,16,"green"), box(0,4,1,9,1,14,"violet"),
         box(0,7,12,10,7,4,"teal"))
    for row, (name, z) in enumerate((("ruff",-8), ("back_coat",-2), ("rump",5))):
        bone(name, "body", [0,12,z], *coat(row))
    bone("tail", "body", [0,11,11],
         lock((0,11,11),(0,12,19),2.7,"teal"),
         lock((0,12,18),(0,18,19),2.4,"green"),
         lock((0,17,19),(0,21,19.5),2.7,"red"),
         lock((-1,17,19),(-1.7,20,20),1.6,"orange"),
         lock((1,17,19),(2,20.6,19.5),1.6,"pink"))
    bone("head", "body", [0,13,-8],
         box(0,6,-9,14,14,6,"fur"), box(0,7,-12,13,12,2.5,"gum"),
         box(0,7.6,-13.2,11.8,10.8,.7,"throat"))
    bone("mane", "head", [0,13,-10], *mane())
    # Short staggered rows stay behind the closed mask. No coplanar teeth.
    for sign, side in ((-1,"right"), (1,"left")):
        bone(side+"_mask", "head", [sign*6.8,13,-13.8],
             box(sign*3.5,7,-15.3,7,12,2.6,"mask",front=144 if sign<0 else 200),
             box(sign*2.6,19,-15,5.2,1,2.3,"mask"),
             box(sign*2.6,6,-15,5.2,1,2.3,"mask"),
             box(sign*7.4,9,-14.9,.8,8,2.1,"fur"))
    for row, y in (("upper",18), ("lower",8)):
        teeth = bone(row+"_teeth", "head", [0,y,-13.7])
        for i in range(7):
            x = (i-3)*1.48
            length = 2.6 if i in (1,5) else 1.6
            base = y-length if row == "upper" else y
            teeth.extend([box(x,base,-13.72,1.15,length,.45,"claw"),
                          box(x,base-.74 if row=="upper" else base+length,-13.72,
                              .56,.74,.4,"claw")])
    for end, z in (("front",-6), ("back",7)):
        for side, sign in (("right",-1), ("left",1)):
            x = sign*(6.7 if end=="front" else 5.6)
            name = side+"_"+end
            leg = bone(name, "body", [x,10,z],
                       box(x,4,z,4.2,7.5,5,"fur"), box(x,2,z-.5,3.8,3,4.2,"mask"))
            for k, color in enumerate(("teal", "blue", "violet")):
                leg.append(lock((x+sign*1.7,9,z-2+k*1.7),
                                (x+sign*2.5,4.3+k*.45,z+k*1.7),1.9,color))
            paw = bone(name+"_paw", name, [x,2.5,z],
                       box(x,.15,z-1.8,5.4,2.7,6.3,"paw"))
            for dx in (-1.8,0,1.8):
                paw.extend([box(x+dx,0,z-4.6,1.6,2.1,2,"mask"),
                            box(x+dx,.2,z-5.8,.75,1.1,1.15,"claw")])
    return bones


if __name__ == "__main__":
    texture()
    desc = {"identifier": "geometry.poppy_playtime_kit.yarnaby",
            "texture_width": 256, "texture_height": 256,
            "visible_bounds_width": 4.5, "visible_bounds_height": 3.5,
            "visible_bounds_offset": [0,1,0]}
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": model()}]}
    (RP / "models/entity/yarnaby.geo.json").write_text(json.dumps(geo, indent=2)+"\n")
