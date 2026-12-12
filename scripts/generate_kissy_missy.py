"""Build Kissy Missy's plush model and pixel texture. Requires Pillow."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {"fur": "#ed78af", "rose": "#ce5597", "fluff": "#f58dbd",
          "mitten": "#ffd457", "ribbon": "#65bde2", "knot": "#378bac"}


def plush_atlas(colors):
    rng = Random(502)
    atlas = Image.new("RGB", (128, 128))
    for i, (material, color) in enumerate(colors.items()):
        rgb = ImageColor.getrgb(color)
        tile = Image.new("RGB", (32, 32))
        for y in range(32):
            for x in range(32):
                shade = rng.randint(-4, 4)
                if material in ("fur", "rose", "fluff") and (x+y//2) % 6 == 0 and y % 5 < 3:
                    shade += 10
                tile.putpixel((x,y), tuple(max(0, min(255, c+shade)) for c in rgb))
        atlas.paste(tile, (i % 4 * 32, i // 4 * 32))
    return atlas


def texture():
    atlas = plush_atlas(COLORS)

    # Both eyes and the lips share the front of the head to stay steady at any angle.
    face = Image.new("RGB", (64, 40))
    fur = atlas.crop((0, 0, 32, 32))
    for x in (0, 32):
        for y in (0, 32):
            face.paste(fur, (x, y))
    draw = ImageDraw.Draw(face)
    for x in (20, 43):
        for offset in (-4, 0, 4):
            draw.line((x+offset, 9, x+offset*1.5, 3), fill="#402638", width=2)
        draw.ellipse((x-6, 6, x+6, 21), fill="#fff1df")
        draw.ellipse((x-4, 8, x+4, 20), fill="#271f2c")
        draw.rectangle((x-2, 9, x, 11), fill="#ffffff")
    draw.polygon([(5,23),(9,21),(18,25),(26,27),(37,27),(46,25),(55,21),(59,23),
                  (54,29),(42,34),(33,36),(22,34),(11,29)], fill="#cd304d")
    draw.line([(9,24),(19,28),(31,31),(43,29),(55,24)], fill="#621d38", width=2)
    atlas.paste(face, (0, 72))
    atlas.save(RP / "textures/entity/kissy_missy.png")


def box(x, y, z, width, height, depth, color):
    slot = list(COLORS).index(color)
    return {"origin": [x, y, z], "size": [width, height, depth],
            "uv": [slot % 4 * 32, slot // 4 * 32]}


def bone(name, parent, pivot, cubes):
    result = {"name": name, "pivot": pivot, "cubes": cubes}
    if parent:
        result["parent"] = parent
    return result


def model():
    front = box(-6.5, 38, -4.5, 13, 8, 7, "fur")
    front["uv"] = {side: {"uv": [0,0], "uv_size": [13,8]}
                   for side in ("east","west","up","down","south")}
    front["uv"]["north"] = {"uv": [0,72], "uv_size": [64,40]}
    head = [front, box(-5,36.8,-4,10,1.2,6,"fur"), box(-3,35.8,-3.3,6,1,5,"fluff"),
            box(-5,46,-3.2,10,1.3,5.6,"fur")]
    torso = [box(-3.9,21,-2.4,7.8,12,4.8,"fur"), box(-4.7,29,-2.5,9.4,5,5,"fur"),
             box(-2.4,33.8,-1.9,4.8,3,3.8,"rose"), box(-1,32,-3.6,2,2,1.5,"knot")]
    bones = [bone("body", None, [0,21,0], torso), bone("head", "body", [0,36,0], head)]
    for side, sign in (("left",1), ("right",-1)):
        def mirror(x, y, z, w, h, d, color):
            return box(x if sign == 1 else -x-w, y, z, w, h, d, color)

        head.extend([mirror(6.5,41,-3.8,1.5,4.7,5.4,"fur"),
                     mirror(7,44.8,-2.8,1.6,2.5,3.8,"fluff"),
                     mirror(5.4,46,-2.8,1.5,2,3.7,"fur")])
        torso.extend([mirror(0.9,32,-3.4,1.4,2,1,"ribbon"),
                      mirror(2.3,31.6,-3.35,1.2,2.8,1,"ribbon")])
        bones.append(bone(side+"_arm","body",[sign*5.5,32.5,0],[
            mirror(4.4,19.5,-1.5,2.8,13.8,3.1,"fur")]))
        bones.append(bone(side+"_forearm",side+"_arm",[sign*5.9,20.2,0],[
            mirror(4.6,9.3,-1.4,2.6,11,2.9,"fur"),
            mirror(4.2,5.5,-1.8,3.3,4,3.4,"mitten"),
            mirror(3.4,7,-2,1.1,1.8,2.1,"mitten")]))
        bones.append(bone(side+"_leg","body",[sign*2.2,21.5,0],[
            mirror(0.85,2.6,-1.55,2.9,19.4,3.1,"fur"),
            mirror(0.55,0,-3.7,3.7,2.8,5.4,"mitten"),
            mirror(0.65,0,-4.6,3.5,1.7,0.9,"mitten")]))
    desc = {"identifier": "geometry.poppy_playtime_kit.kissy_missy", "texture_width": 128,
            "texture_height": 128, "visible_bounds_width": 3, "visible_bounds_height": 4,
            "visible_bounds_offset": [0, 1.5, 0]}
    geo = {"format_version":"1.12.0", "minecraft:geometry":[{"description":desc, "bones":bones}]}
    (RP / "models/entity/kissy_missy.geo.json").write_text(json.dumps(geo, indent=2)+"\n")


if __name__ == "__main__":
    texture()
    model()
