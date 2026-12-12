"""Rebuild both Doey models and their shared marbled dough atlas (Pillow)."""
import json
import math
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {"blue": "#59b6d7", "fold": "#3998bc", "red": "#d64844", "gold": "#f6be39",
          "orange": "#ef8838", "hat": "#284878", "band": "#152b4b", "eye": "#26242c",
          "gum": "#9f4250", "throat": "#4a2839", "fang": "#e3c0a5", "glint": "#ffd8ab"}


def box(x, y, z, w, h, d, color):
    slot = list(COLORS).index(color)
    return {"origin": [x, y, z], "size": [w, h, d], "uv": [slot % 4 * 128, slot // 4 * 128]}


def bone(name, parent, pivot, *cubes):
    result = {"name": name, "pivot": pivot, "cubes": list(cubes)}
    if parent:
        result["parent"] = parent
    return result


def bowler(x, y, z):
    return [box(x-5,y,z-4,10,0.9,8,"hat"), box(x-3.9,y+0.9,z-3,7.8,1.3,6,"band"),
            box(x-3.7,y+2.2,z-2.9,7.4,2,5.8,"hat"), box(x-2.8,y+4.2,z-2.2,5.6,0.8,4.4,"hat")]


def friendly():
    bones = [
        bone("dough", None, [0,0,0],
             box(-6,4,-4,12,15,8,"blue"), box(-7,7,-4.5,14,9,9,"blue"),
             box(-5,7,-5,10,7,1,"blue"), box(-4.5,18,-3.5,9,2,7,"blue"),
             box(-2.5,20,-2.5,5,2.5,5,"fold"),
             box(-5,12,-5.3,3,1.4,0.6,"gold"), box(-2,11,-5.3,2.1,1.3,0.6,"gold"),
             box(2.5,12,-5.3,2.6,1.5,0.6,"orange"), box(1.2,11,-5.4,1.8,1.4,0.6,"orange"),
             box(-1.2,7,-5.25,1.6,3.2,0.6,"red"), box(0.3,9,-5.3,1.5,1.3,0.6,"red")),
        bone("head", "dough", [0,22,0],
             box(-5.6,22,-4.7,11.2,7,9,"blue"), box(-4.4,29,-4,8.8,1.2,7.5,"blue"),
             box(-4,21.3,-4,8,1,8,"blue"), box(-3.4,25.6,-4.95,1.3,1.7,0.5,"eye"),
             box(2.1,25.6,-4.95,1.3,1.7,0.5,"eye"), box(-2.6,23.3,-4.96,5.2,0.55,0.5,"eye"),
             box(-3.2,23.75,-4.96,0.7,0.65,0.5,"eye"), box(2.5,23.75,-4.96,0.7,0.65,0.5,"eye")),
        bone("hat", "dough", [0,30.2,0], *bowler(0,30.2,0))]
    for side, sign, color in [("right",-1,"gold"), ("left",1,"orange")]:
        x = sign * 7.5
        bones.append(bone(side+"_arm", "dough", [x,18,0],
                          box(x-1.8,11,-1.8,3.6,7.5,3.6,color),
                          box(x-2.4,7,-2.5,4.8,5,4.8,color),
                          box(x-2.4,5.8,-2.4,4.8,2,4.2,color),
                          box(x-1.5,6.8,-3.4,2.3,2.6,1.6,color)))
        bones.append(bone(side+"_leg", "dough", [sign*3.5,5,0],
                          box(sign*3.5-2.3,0,-3.5,4.6,5,6,"red")))
    return bones


def monster():
    bones = [
        bone("body", None, [0,12,0], box(-7,9,-5,14,12,18,"blue"),
             box(-8,11,-3,16,7,14,"fold"), box(-6,20,-2,12,2,13,"blue"),
             box(-5,9,12,10,8,6,"blue"), box(-6,11,-7,12,10,3,"throat")),
        bone("tail","body",[0,13,15], box(-3.5,10,15,7,5,9,"fold"),
             box(-2.5,9,23,5,4,7,"blue"), box(-1.5,8,29,3,3,6,"orange")),
        bone("upper_jaw","body",[0,21,-5],box(-8,20,-19,16,4.5,15,"blue"),
             box(-7,24.5,-16,14,2,11,"blue"),box(-7.7,19.5,-19,15.4,0.8,14,"gum"),
             box(-6.8,24,-16.5,2.5,1.8,1.5,"eye"),box(4.3,24,-16.5,2.5,1.8,1.5,"eye"),
             *bowler(0,26.5,-8)),
        bone("lower_jaw","body",[0,16,-5],box(-8,14,-19,16,4,15,"fold"),
             box(-7.7,18,-19,15.4,1.3,14,"gum"),box(-6.1,19.3,-17.8,12.2,0.35,9,"throat"))]
    for x in (-6.6,-3.4,0,3.4,6.6):
        bones[2]["cubes"].append(box(x-0.45,18.5,-18.6,0.9,1.5,1.2,"fang"))
    for i,(color,x,y) in enumerate([("gold",-4.8,19.5),("red",0,21.5),("orange",4.8,19.5)]):
        head = box(x-2,y,-15.4,4,3.9,3.8,color)
        base_uv = head["uv"]
        head["uv"] = {side: {"uv": base_uv, "uv_size": [4, 4]}
                      for side in ("east", "west", "up", "down", "south")}
        head["uv"]["north"] = {"uv": [16 + i*64, 400], "uv_size": [32, 32]}
        bones.append(bone("inner_head_"+str(i+1),"body",[x,y,-10],
                          box(x-1.2,y-2,-13,2.4,3.2,6,"gum"),
                          head, box(x-1.5,y+3.9,-15,3,0.6,3,color)))
    for side, sign, color in [("right",-1,"gold"),("left",1,"orange")]:
        for end,z,shade in [("front",-2,color),("hind",10,"red")]:
            x = sign*7
            bones.append(bone(f"{side}_{end}","body",[x,14,z],
                              box(x-2,5,z-2,4,10,5,shade),box(x-2.6,1,z-2,5.2,5,5.5,shade),
                              box(x-3,0,z-4,6,2.5,7,shade)))
    return bones


def generate():
    image = Image.new("RGB", (512,512))
    rng = Random(1322)
    for i, color in enumerate(COLORS.values()):
        rgb = ImageColor.getrgb(color)
        tile = Image.new("RGB",(128,128))
        for y in range(128):
            for x in range(128):
                swirl = math.sin(0.16*x + 0.11*y + 2*math.sin(0.14*y))
                light = round(3*swirl + rng.uniform(-2,2))
                tile.putpixel((x,y),tuple(min(255,max(0,c+light)) for c in rgb))
        image.paste(tile,(i%4*128,i//4*128))
    for i, color in enumerate(("gold", "red", "orange")):
        slot = list(COLORS).index(color)
        u, v = slot % 4 * 128, slot // 4 * 128
        face = image.crop((u, v, u+32, v+32))
        draw = ImageDraw.Draw(face)
        for x in (5, 20):
            draw.rectangle((x, 8, x+6, 15), fill=COLORS["eye"])
        draw.rectangle((10, 22, 21, 26), fill=COLORS["throat"])
        image.paste(face, (16 + i*64, 400))
    image.save(RP / "textures/entity/doey_dough.png")
    for name, bones in [("friendly_doey",friendly()),("monster_doey",monster())]:
        desc = {"identifier":"geometry.poppy_playtime_kit."+name,"texture_width":512,
                "texture_height":512,"visible_bounds_width":6,"visible_bounds_height":4,
                "visible_bounds_offset":[0,1.5,0]}
        geo = {"format_version":"1.12.0","minecraft:geometry":[{"description":desc,"bones":bones}]}
        (RP / f"models/entity/{name}.geo.json").write_text(json.dumps(geo,indent=2)+"\n")


if __name__ == "__main__":
    generate()
