# /// script
# dependencies = ["pillow"]
# ///
"""Build Bobby BearHug's articulated plush and pixel atlas with uv run."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {
    "plush": "#c53845", "shadow": "#982133", "rose": "#e5505c", "lining": "#743144",
    "pad": "#eb8083", "claw": "#251927", "nose": "#382737", "seam": "#62152b",
    "gold": "#f99f2d", "sun": "#ffe053", "glint": "#ffffab", "mouth": "#120a18",
}


def texture():
    rng = Random(114)
    atlas = Image.new("RGB", (256, 256))
    for i, color in enumerate(COLORS.values()):
        rgb = ImageColor.getrgb(color)
        for x in range(64):
            for y in range(64):
                shade = rng.randrange(-10, 11)
                if i < 5:
                    shade += (-9, 0, 7, 1)[(x + y // 3) % 4]
                atlas.putpixel((i%4*64+x, i//4*64+y),
                               tuple(max(0, min(255, c+shade)) for c in rgb))

    # A continuous face across adjoining rows of cubes. The eyes, highlights
    # and deep smile are all painted into the plush, with no floating layers.
    face = Image.new("RGB", (120, 102))
    for x in range(120):
        for y in range(102):
            light = int(24 - .013*(x-60)**2 - .005*(y-36)**2) + rng.randrange(-6, 7)
            face.putpixel((x,y), (203+light, max(12,55+light), 73+light))
    draw = ImageDraw.Draw(face)
    draw.line((59,0,59,44), fill="#a52a40")
    for y in range(2, 37, 6):
        draw.line((58,y,61,y+1), fill="#ec6671")
    for x in (38, 82):
        draw.ellipse((x-21, 4, x+21, 48), fill="#912039")
        draw.ellipse((x-19, 7, x+19, 47), fill="#3d132a")
        draw.ellipse((x-17, 9, x+17, 46), fill="#08070d")
        draw.ellipse((x-5,23,x+5,33), fill="#55525f")
        draw.ellipse((x-4,24,x+4,32), fill="#fffef6")
        draw.ellipse((x-2,26,x+2,30), fill="#161322")
        draw.point((x-1,27), fill="white")
    draw.ellipse((39,41,81,61), fill="#eb7279")
    grin = [(3,42),(14,49),(34,57),(49,60),(60,58),(71,60),(86,57),
            (106,49),(117,42),(111,60),(102,70),(86,84),(70,94),
            (60,96),(50,94),(34,84),(18,70),(9,60)]
    draw.line(grin+[grin[0]], fill="#f16b75", width=5)
    draw.polygon(grin, fill="#09060e")
    atlas.paste(face, (128,150))
    atlas.save(RP / "textures/entity/bobby_bearhug.png")


def box(x, y, z, w, h, d, color, *, pitch=0, roll=0):
    slot = list(COLORS).index(color)
    cube = {"origin": [round(x-w/2,3), round(y,3), round(z-d/2,3)],
            "size": [w,h,d], "uv": [slot%4*64, slot//4*64]}
    if pitch or roll:
        cube.update(pivot=[x,round(y+h/2,3),z], rotation=[pitch,0,roll])
    return cube


def face_parts():
    parts = []
    # (bottom, top, width) in model units, six texture pixels per unit.
    for low, high, width in [(21,22,6),(22,23,10),(23,25,14),(25,27,17),
                             (27,31,20),(31,35,17),(35,37,15),(37,38,11)]:
        part = box(0,low,-14,width,high-low,10,"plush")
        part["uv"] = {side: {"uv": [0,0], "uv_size": [10,high-low]}
                      for side in ("south","west","east","up","down")}
        part["uv"]["north"] = {"uv": [128+3*(20-width),150+6*(38-high)],
                               "uv_size": [width*6,(high-low)*6]}
        parts.append(part)
    parts.extend([box(0,29.3,-19.55,3,1,1.4,"nose"),
                  box(0,28.85,-19.52,1.8,.45,1.2,"claw"),
                  box(-.5,30,-20.27,1.2,.18,.15,"lining")])
    return parts


def model():
    bones = []

    def bone(name, parent, pivot, *parts):
        entry = {"name": name, "pivot": pivot, "cubes": list(parts)}
        if parent:
            entry["parent"] = parent
        bones.append(entry)
        return entry["cubes"]

    bone("body", None, [0,30,9],
         box(0,25,1,10,10,20,"plush"), box(0,27,0,9,10,16,"rose"),
         box(0,24,9,11,10,8,"plush"), box(0,24,-6,13,10,6,"plush"),
         box(0,26,-9,8,9,6,"shadow"), box(0,30,14,4,4,4,"rose"),
         box(0,26,1,10.3,.65,14,"seam"))
    bone("head", "body", [0,30,-9], *face_parts())
    # Two lobes and a stepped point. The pendant swings clear of the chin.
    bone("heart", "body", [0,25,-9],
         box(-1.4,20.5,-10,.6,5,1,"gold",roll=26),
         box(1.4,20.5,-10,.6,5,1,"gold",roll=-26),
         box(0,18,-10.4,4.8,2,1,"gold"),
         box(0,17,-10.4,3,1,1,"gold"),
         box(0,16,-10.4,1.4,1,1,"gold"),
         box(-1.4,20,-10.4,2,1,1,"sun"), box(1.4,20,-10.4,2,1,1,"sun"),
         box(0,18.45,-11,4,.9,.35,"sun"), box(-1.25,19.4,-11,.65,.7,.35,"glint"))
    for side, s in (("right",-1),("left",1)):
        x = s*7.15
        bone(side+"_ear", "head", [x,35,-13],
             box(x,35,-13,5.5,5,3.6,"plush"),
             box(x,40,-13,3.6,1,3,"rose"),
             box(x+s*2.95,36,-13,1,3,3,"rose"),
             box(x,36,-14.95,3.8,3.5,.65,"lining"),
             box(x,36.25,-15.32,2.6,2.5,.25,"pad"))
        for end, z in (("front",-6), ("back",9)):
            front = end == "front"
            name = side+"_"+end
            hip = s*(7 if front else 5.7)
            knee = hip+s*.65
            joint = z+(2 if front else -2)
            ankle = z+(-2 if front else 1)
            bone(name, "body", [hip,30,z],
                 box(hip,26,z,5,7,5,"plush"),
                 box(hip+s*.3,16,z+(1 if front else -1),3.3,11,3.4,"plush",
                     pitch=10 if front else -10, roll=-s*3),
                 box(knee,14.5,joint,3.6,3,3.6,"shadow"))
            bone(name+"_lower", name, [knee,16,joint],
                 box(knee,4,(ankle+joint)/2,2.8,12,3.1,"plush", pitch=-18 if front else 14),
                 box(knee,3,ankle,3.8,4,4,"rose"),
                 box(knee,2,ankle,4.3,1.6,4.7,"shadow"))
            paw = bone(name+"_paw", name+"_lower", [knee,3,ankle],
                       box(knee,.4,ankle-.5,5.4,2.6,5.2,"plush"))
            for i in (-1,0,1):
                toe = knee + 2.1*i
                toe_z = ankle - 3 + abs(i)*.48
                paw.extend([box(toe,0,toe_z,2,2.1,3.3,"rose"),
                            box(toe,.3,toe_z-1.3,1.65,1.45,1,"pad"),
                            box(toe,.6,toe_z-2,.85,.9,1.5,"claw",pitch=15)])
    return bones


if __name__ == "__main__":
    texture()
    desc = {"identifier": "geometry.poppy_playtime_kit.bobby_bearhug",
            "texture_width": 256, "texture_height": 256,
            "visible_bounds_width": 5, "visible_bounds_height": 4.5,
            "visible_bounds_offset": [0,1.45,0]}
    geo = {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": model()}]}
    (RP / "models/entity/bobby_bearhug.geo.json").write_text(json.dumps(geo, indent=2)+"\n")
