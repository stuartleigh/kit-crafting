"""Build Miss Delight's doll model and pixel atlas with Pillow."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
PALETTE = {
    "porcelain": "#edbb90", "gold": "#e5a536", "curl": "#ffc859", "shadow": "#b66a20",
    "blouse": "#22888d", "collar": "#fff1cb", "sleeve": "#dfb739", "bow": "#bd3027",
    "skirt": "#b33724", "pleat": "#8f241e", "shoe": "#692027", "wood": "#724435",
}


def draw_face(tile):
    draw = ImageDraw.Draw(tile)
    ink = "#301827"
    # Keep the eyes, cracked paint and grin on a single surface.
    for x in (16, 43):
        draw.ellipse((x-10, 12, x+10, 32), fill="#a86d60")
        draw.ellipse((x-9, 13, x+9, 30), fill="#fff1d8", outline=ink, width=2)
        draw.ellipse((x-6, 16, x+6, 28), fill="#65959b", outline=ink)
        draw.ellipse((x-4, 17, x+4, 27), fill=ink)
        draw.rectangle((x-2, 18, x, 20), fill="#ffffff")
    draw.ellipse((1, 29, 11, 39), fill="#db5e51")
    draw.ellipse((48, 29, 58, 39), fill="#db5e51")
    draw.line([(4,18),(9,12),(17,10)], fill="#743c2c", width=2)
    draw.line([(39,10),(46,9),(53,14)], fill="#743c2c", width=2)
    draw.line([(32,0),(28,9),(32,14),(26,22),(29,27)], fill="#854841", width=2)
    draw.line([(29,10),(23,8),(19,12)], fill="#854841")
    draw.polygon([(5,26),(14,32),(29,34),(46,31),(55,25),(49,39),(40,48),
                  (30,51),(19,47),(10,38)], fill="#953b3d")
    draw.polygon([(8,29),(17,35),(39,35),(52,29),(44,41),(33,47),
                  (23,45),(14,39)], fill="#250f1e")
    for x, y in [(13,33),(18,35),(23,35),(28,35),(33,35),(38,34),(43,33)]:
        draw.rectangle((x,y,x+3,y+3), fill="#fff0c9")
    for x,y in [(21,42),(26,43),(31,44),(36,42)]:
        draw.rectangle((x,y,x+3,y+2), fill="#f1d7b5")
    draw.line([(43,42),(46,48),(42,51),(44,55)], fill="#78483a", width=2)


def texture():
    rng = Random(111)
    atlas = Image.new("RGB", (256, 256))
    for index, (material, color) in enumerate(PALETTE.items()):
        rgb = ImageColor.getrgb(color)
        tile = Image.new("RGB", (64, 64))
        for y in range(64):
            for x in range(64):
                light = rng.randint(-6, 6)
                if material in ("gold", "curl", "shadow") and (x + y//6) % 4 == 0:
                    light += 12
                tile.putpixel((x,y), tuple(min(255, c+light) for c in rgb))
        if material in ("skirt", "pleat"):
            draw = ImageDraw.Draw(tile)
            for y in range(2, 64, 7):
                for x in range(2 + (y//7 % 2)*4, 64, 8):
                    draw.rectangle((x,y,x+1,y+1), fill="#f5af79")
        atlas.paste(tile, ((index%4)*64, (index//4)*64))

    face = atlas.crop((0,0,60,56))
    draw_face(face)
    atlas.paste(face, (0,192))
    bib = atlas.crop((0,64,40,100))
    draw = ImageDraw.Draw(bib)
    draw.line([(19,15),(21,6)], fill="#583328", width=3)
    draw.polygon([(21,9),(25,4),(32,5),(27,10)], fill="#84c13c")
    draw.polygon([(8,17),(13,12),(20,14),(27,12),(32,17),(30,25),
                  (24,31),(20,29),(15,31),(9,25)], fill="#cb3025")
    draw.rectangle((12,16,15,19), fill="#ffac6a")
    atlas.paste(bib, (80,200))
    atlas.save(RP / "textures/entity/miss_delight.png")


def box(x, y, z, width, height, depth, material, front=None):
    """Place the centre of the bottom face at x, y, z."""
    slot = list(PALETTE).index(material)
    uv = [slot%4*64, slot//4*64]
    cube = {"origin": [round(x-width/2,3), y, round(z-depth/2,3)],
            "size": [width, height, depth], "uv": uv}
    if front or material in ("skirt", "pleat"):
        scale = 3 if material in ("skirt", "pleat") else 1
        faces = {}
        for side in ("north","south","east","west","up","down"):
            w = depth if side in ("east","west") else width
            h = depth if side in ("up","down") else height
            faces[side] = {"uv": uv, "uv_size": [max(1,round(w*scale)), max(1,round(h*scale))]}
        if front:
            faces["north"] = {"uv": front[:2], "uv_size": front[2:]}
        cube["uv"] = faces
    return cube


def bone(name, parent, pivot, *cubes):
    result = {"name": name, "pivot": pivot, "cubes": list(cubes)}
    if parent:
        result["parent"] = parent
    return result


def head():
    doll = bone("head", "torso", [0,28,0],
                box(0,29,-0.6,9,8.4,7,"porcelain",[0,192,60,56]),
                box(0,28,-0.5,6.8,1,5.8,"porcelain"),
                box(0,28,3,10.6,9,3.8,"shadow"),
                box(0,37.4,0,10.6,1.4,8.5,"gold"),
                box(0,38.8,0.2,8,0.8,6.6,"curl"),
                box(-1.6,36.65,-4.1,6.5,1.2,1.2,"gold"),
                box(-3,36,-4.3,3.4,0.7,1.1,"curl"),
                box(-4.8,37.5,-3.5,1.7,2,2,"bow"),
                box(-2.6,38,-3.4,1.8,1.9,2,"bow"),
                box(-3.7,37.9,-4.5,1.2,1.35,1,"skirt"))
    for sign in (-1,1):
        doll["cubes"].extend([
            box(sign*5.25,30,-0.4,1.6,7.6,6.7,"gold"),
            box(sign*5.95,28,0.3,1.4,6.4,5.5,"curl"),
            box(sign*5.7,26,-0.4,3.7,4.5,6.4,"gold"),
            box(sign*5.6,26.4,-3.9,3,3.4,1,"curl"),
            box(sign*5.5,27.1,-4.5,1.8,1.9,0.5,"shadow"),
            box(sign*5.2,27.6,-4.8,1,1,0.5,"gold"),
        ])
    return doll


def costume():
    bones = [
        bone("waist", None, [0,18,0],
             box(0,15,0,8.5,4,6,"skirt"), box(0,18.6,0,8.8,1,6.3,"pleat"),
             box(0,10,0,3.8,6,7.4,"pleat"), box(0,8.5,0,2.6,1.5,7.6,"skirt")),
        bone("torso", "waist", [0,19,0],
             box(0,19,0,7.5,7,5.4,"blouse",[80,200,40,36]),
             box(0,26,0,4,2.6,3.6,"porcelain"),
             box(-1.55,24.9,-2.9,2.7,1.6,0.8,"collar"),
             box(1.55,24.9,-2.9,2.7,1.6,0.8,"collar"),
             box(0,24.4,-3.25,1.45,1.5,0.7,"bow")),
        head(),
    ]
    for side, sign in (("right",-1), ("left",1)):
        x = sign * 2.25
        # The uneven panels follow the legs separately as she runs.
        hem = 8 if sign < 0 else 5.5
        bones.append(bone(side+"_hem", "waist", [sign*0.2,17,0],
                          box(sign*2.6,12,0,5,4.6,7,"skirt"),
                          box(sign*3,hem,0,5.8,12-hem,8.2,"skirt"),
                          box(sign*5.3,hem-1.3,-0.3,1.5,5.4,6.4,"pleat"),
                          box(sign*3.6,hem-0.9,-2.5,1.8,1,2.8,"skirt"),
                          box(sign*2.4,hem-1.6,2.8,3.7,1.7,2.4,"pleat")))
        bones.append(bone(side+"_leg", "waist", [x,16,0],
                          box(x,2,0,2.2,14.2,2.3,"porcelain"),
                          box(x,0,-0.9,3.3,2.2,4.7,"shoe"),
                          box(x,0,-3.3,3,1.6,1,"shoe"),
                          box(x,1.9,-2.1,2.7,0.7,1.4,"bow")))
        x = sign * 4.8
        bones.append(bone(side+"_arm","torso",[x,25,0],
                          box(x,21,0,3.2,5.2,3.8,"sleeve"),
                          box(x,20.3,0,3.5,1,3.9,"collar"),
                          box(x,19,0,2.3,1.5,2.5,"porcelain")))
        bones.append(bone(side+"_forearm",side+"_arm",[x,19.5,0],
                          box(x,14,0,2,6,2.1,"porcelain"),
                          box(x,12.4,-0.15,2.5,2.3,2.3,"porcelain"),
                          box(x-sign*1.2,13,-0.7,1.1,1.4,1.4,"porcelain"),
                          box(x,11.6,-0.6,2.1,1,1.5,"porcelain")))
    # A blocky starburst prop attached to the doll's curled hand.
    star = bone("starburst", "right_forearm", [-4.8,13.4,-0.8],
                box(-4.8,10,-0.8,0.7,12,0.7,"wood"),
                box(-4.8,20.6,-0.8,3.2,3.2,2.5,"wood"),
                box(-4.8,21.2,-2.2,2,2,0.7,"bow"))
    for i in range(12):
        petal = box(-4.8,23.5,-0.8,1,3 if i%2 else 3.6,1.1,("shadow","wood","sleeve")[i%3])
        petal.update(pivot=[-4.8,22.2,-0.8], rotation=[0,0,i*30])
        star["cubes"].append(petal)
    bones.append(star)
    return bones


if __name__ == "__main__":
    texture()
    desc = {"identifier": "geometry.poppy_playtime_kit.miss_delight",
            "texture_width": 256, "texture_height": 256, "visible_bounds_width": 4,
            "visible_bounds_height": 4, "visible_bounds_offset": [0,1.3,0]}
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": costume()}]}
    (RP / "models/entity/miss_delight.geo.json").write_text(json.dumps(geo, indent=2)+"\n")
