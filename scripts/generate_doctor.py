# /// script
# dependencies = ["pillow"]
# ///
"""Build The Doctor's jointed model and emissive screen. Run with uv run."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {
    "cloth": "#20202b", "fold": "#151620", "lapel": "#353746", "lining": "#0e0d19",
    "steel": "#797e8b", "joint": "#373948", "silver": "#acb0b7", "rim": "#292a37",
    "cap": "#575964", "black": "#090c18", "cable": "#554456", "light": "#ff242d",
}


def texture():
    rng = Random(1006)
    atlas = Image.new("RGBA", (256, 256), "#0a0a14")
    for n, (key, color) in enumerate(COLORS.items()):
        for x in range(64):
            for y in range(64):
                shade = rng.randint(-4, 4)
                if key in ("cloth", "fold", "lapel"):
                    shade += (x // 2 % 3 - 1) * 3
                elif key in ("steel", "silver", "cap", "joint"):
                    shade += (8, 0, -4, -9, 4, 0)[(x + y // 5) % 6]
                rgb = tuple(max(0, min(255, c + shade)) for c in ImageColor.getrgb(color))
                atlas.putpixel((n % 4 * 64 + x, n // 4 * 64 + y),
                               (*rgb, 75 if key == "light" else 255))

    # One surface for the entire eye. The material reads alpha as emissivity.
    face = Image.new("RGBA", (96, 64), "#070819")
    draw = ImageDraw.Draw(face)
    for _ in range(380):
        x, y = rng.randrange(96), rng.randrange(64)
        draw.line((x, y, x + rng.randrange(1, 7), y), rng.choice(["#19214e", "#111035", "#292550"]))
    draw.ellipse((12, 9, 84, 52), fill=(94, 6, 33, 180))
    draw.polygon([(7,29),(22,17),(44,12),(62,14),(89,28),(71,43),(51,49),(31,46)],
                 fill=(230, 223, 226, 163))
    draw.ellipse((30, 11, 66, 47), fill="#170d26")
    draw.ellipse((33, 14, 63, 44), fill=(209, 5, 36, 80))
    draw.ellipse((37, 18, 59, 40), fill=(71, 1, 20, 166))
    draw.ellipse((41, 22, 55, 36), fill=(255, 35, 19, 45))
    draw.ellipse((45, 26, 51, 32), fill=(255, 178, 108, 45))
    draw.rectangle((38, 18, 42, 22), fill=(255, 241, 237, 52))
    draw.polygon([(0,0),(95,0),(95,26),(70,19),(48,16),(25,18),(0,29)], fill="#090a1b")
    for y in range(2, 64, 4):
        for x in range(96):
            r, g, b, a = face.getpixel((x,y))
            face.putpixel((x,y), (int(r*.78), int(g*.78), int(b*.78), a))
    atlas.paste(face, (0, 192))
    atlas.save(RP / "textures/entity/doctor.png")


def box(x, y, z, w, h, d, material, tilt=0):
    """Centre the bottom of a cuboid on x,y,z."""
    slot = list(COLORS).index(material)
    uv = [slot % 4 * 64, slot // 4 * 64]
    cube = {"origin": [round(x-w/2, 3), y, round(z-d/2, 3)], "size": [w,h,d], "uv": uv}
    if tilt:
        cube.update(pivot=[x, round(y+h/2, 3), z], rotation=[0,0,tilt])
    return cube


def model():
    bones = []

    def bone(name, parent, pivot, *parts):
        item = {"name": name, "pivot": pivot, "cubes": list(parts)}
        if parent:
            item["parent"] = parent
        bones.append(item)
        return item["cubes"]

    bone("body", None, [0, 13, 0],
         box(0, 8, 0, 9, 2, 6, "fold"), box(0, 10, 0, 12.5, 16, 8, "cloth"),
         box(0, 26, 0, 13.5, 7, 8.5, "cloth"), box(0, 33, 0, 8, 2, 6, "lining"),
         box(0, 14, 4, 11, 18, 1, "fold"), box(0, 9, 4, 8, 5, 1, "fold"),
         box(0, 11, -4.06, 1.1, 16, .4, "lining"),
         box(0, 26, -4.3, 2.3, 6, .5, "rim"), box(0, 30, -4.7, 1.6, 1.8, .7, "black"))
    screen = box(0, 35.6, -5.31, 8.6, 5.8, .5, "black")
    screen["uv"] = {face: {"uv": [64,128], "uv_size": [3,3]}
                    for face in ("up","down","south","east","west")}
    screen["uv"]["north"] = {"uv": [0,192], "uv_size": [96,64]}
    head = bone("head", "body", [0, 34, 0],
                box(0, 34.5, -.65, 10.5, 8, 9.6, "rim"),
                box(0, 35, 3.8, 8, 6, 3, "joint"),
                box(0, 42.5, -.7, 10, 1.2, 9, "cap"),
                box(0, 43.7, -.3, 8, .6, 7, "steel"),
                box(0, 41.4, -5.3, 10.4, 1, 1.3, "cap"), screen,
                box(3.6, 34.9, -5.55, .72, .32, .3, "light"))
    for side, s in (("right", -1), ("left", 1)):
        for y in (36, 37.2, 38.4, 39.6):
            head.append(box(s*5.25, y, .5, .32, .55, 4.5, "black"))
        bones[0]["cubes"].extend([
            box(s*5.5, 30, .15, 5, 3.6, 9, "lapel", s*15),
            box(s*3.2, 26.5, -4.48, 2.6, 7.5, .85, "cap", s*29),
            box(s*3.4, 25.7, -4.6, 1.6, 5.8, .76, "lapel", -s*19),
            box(s*4.8, 11, -3.9, 1.5, 14, .7, "fold", s*4),
            box(s*2.5, 9, -3.85, 1.15, 11, .56, "rim", -s*3),
        ])
        # Segmented steel arms, with the sleeve ending just before the hinge.
        x = s*8.45
        bone(side+"_arm", "body", [x, 31, 0],
             box(x, 28, 0, 3.6, 4, 5, "cloth"),
             box(x, 23, 0, 2.9, 5, 4, "fold"),
             box(x, 20, 0, 1.45, 3.4, 1.45, "steel"),
             box(x, 19, 0, 2.6, 2.5, 2.6, "joint"),
             box(x, 19.5, -1.4, 1.4, 1.4, .5, "silver"))
        bone(side+"_forearm", side+"_arm", [x, 20, 0],
             box(x, 12, 0, 1.2, 7, 1.2, "steel"),
             box(x+s*.85, 13, .25, .45, 6, .5, "cable"),
             box(x, 11.5, 0, 1.9, 1.8, 1.9, "joint"),
             box(x, 10.7, 0, 1, 1.2, 1, "silver"))
        bone(side+"_hand", side+"_forearm", [x,11,0],
             box(x, 9, -.1, 2.7, 2.2, 1.8, "joint"),
             box(x-s*1.6, 8.9, -.85, .74, 1.5, .8, "silver", -s*26))
        fingers = bone(side+"_fingers", side+"_hand", [x,9,-.4])
        for i in range(4):
            fx = round(x+(i-1.5)*.75, 3)
            y = 7.4 if i in (0,3) else 7
            fingers.extend([box(fx,y,-.42,.48,round(9-y,1),.6,"steel"),
                            box(fx,y-.8,-.82,.5,.88,.78,"joint")])
        x = s*3.65
        leg = bone(side+"_leg", "body", [x,10,0],
                   box(x, 3.2, 0, 1.12, 7, 1.12, "joint"),
                   box(x, 2.3, 0, 2, 1.6, 2, "steel"))
        for y in (4.4, 5.35, 6.3, 7.25):
            leg.append(box(x, y, 0, 1.7, .4, 1.7, "silver"))
        foot = bone(side+"_foot", side+"_leg", [x,3,0],
                    box(x, .7, 0, 2.9, 1.8, 3.1, "joint"))
        for dx in (-1.2,0,1.2):
            foot.extend([box(x+dx, .4, -1.8, .65, .7, 2.7, "steel"),
                         box(x+dx, 0, -3.1, .95, .65, 1.2, "silver")])
    return bones


if __name__ == "__main__":
    texture()
    desc = {"identifier":"geometry.poppy_playtime_kit.doctor", "texture_width":256,
            "texture_height":256, "visible_bounds_width":4, "visible_bounds_height":4,
            "visible_bounds_offset":[0,1.5,0]}
    geo = {"format_version":"1.12.0", "minecraft:geometry":[{"description":desc,"bones":model()}]}
    (RP / "models/entity/doctor.geo.json").write_text(json.dumps(geo, indent=2)+"\n")
