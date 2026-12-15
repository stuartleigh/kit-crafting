# /// script
# dependencies = ["pillow"]
# ///
"""Build DogDay's hanging and crawling poses and emissive plush atlas."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {
    "plush": "#de7a31", "rust": "#ae422c", "gold": "#ffc54c", "cuff": "#573130",
    "paw": "#c25435", "seam": "#70302a", "ink": "#211821", "brass": "#db8127",
    "sun": "#ffe978", "shine": "#fff8cc", "steel": "#baa68d", "pad": "#84332c",
}


def swatch(slot):
    if slot < 8:
        return (slot % 4 * 64, slot // 4 * 60, 64, 60)
    return (160 + slot % 2 * 48, 128 + (slot - 8) // 2 * 48, 48, 48)


def texture():
    rng = Random(170)
    atlas = Image.new("RGBA", (256, 256), "#211821")
    for i, (material, color) in enumerate(COLORS.items()):
        r, g, b = ImageColor.getrgb(color)
        u, v, w, h = swatch(i)
        for x in range(w):
            for y in range(h):
                shade = rng.randint(-9, 9)
                if material in ("rust", "plush", "paw"):
                    shade += (-12, 0, 7, 1)[(x + y // 4) % 4]
                alpha = 145 if material in ("sun", "shine") else 255
                atlas.putpixel((u+x, v+y), (r+shade, g+shade, b+shade, alpha))

    # The eye rings share their surface with the sockets so they cannot drift.
    face = Image.new("RGBA", (144, 128))
    draw = ImageDraw.Draw(face)
    draw.rectangle((0, 0, 143, 127), "#df7b32")
    draw.ellipse((71, -12, 144, 75), fill="#b3482d")
    draw.ellipse((-12, 51, 156, 143), fill="#ffbe43")
    draw.line((72, 0, 72, 50), fill="#823e22", width=2)
    for y in range(4, 46, 6):
        draw.line((70, y, 74, y+1), fill="#ef9a53")
    for x in (40, 104):
        draw.ellipse((x-26, 9, x+26, 67), fill="#84392a")
        draw.ellipse((x-23, 12, x+23, 65), fill="#100d17")
        draw.ellipse((x-20, 15, x+20, 62), fill="#090912")
        draw.ellipse((x-8, 31, x+8, 47), fill="#494353")
        draw.ellipse((x-6, 33, x+6, 45), fill=(255, 255, 241, 45))
        draw.ellipse((x-3, 36, x+3, 42), fill="#1d1a29")
    smile = [(5,64),(19,71),(43,78),(59,77),(72,74),(85,77),(101,78),
             (125,71),(139,64),(129,83),(113,99),(90,115),(72,119),
             (54,115),(31,99),(15,83)]
    draw.line(smile + smile[:1], fill="#af5029", width=4)
    draw.polygon(smile, fill="#0e0913")
    for x in range(144):
        for y in range(128):
            r, g, b, a = face.getpixel((x, y))
            if r > 110 and a == 255:
                shade = rng.randrange(-11, 10)
                face.putpixel((x,y), (r+shade, g+shade, b+shade, a))
    atlas.paste(face, (0,128))
    atlas.save(RP / "textures/entity/dogday.png")


def box(x, y, z, w, h, d, material, pitch=0, roll=0):
    """x and z locate the centre of the bottom face."""
    u, v, width, height = swatch(list(COLORS).index(material))
    assert 2*(w+d) <= width and h+d <= height
    part = {"origin": [round(x-w/2,3), y, round(z-d/2,3)],
            "size": [w,h,d], "uv": [u,v]}
    if pitch or roll:
        part.update(pivot=[x,round(y+h/2,3),z], rotation=[pitch,0,roll])
    return part


def head():
    # The stepped cheeks wrap one continuous UV image around the smile.
    parts = []
    for low, high, width in [(8,9,6),(9,10,10),(10,12,14),(12,14,16),
                             (14,17,18),(17,21,16),(21,23,14),(23,24,10)]:
        part = box(0,low,-7,width,high-low,10,"plush")
        part["uv"] = {side: {"uv": [0,0], "uv_size": [10,high-low]}
                      for side in ("south","east","west","up","down")}
        part["uv"]["north"] = {"uv": [4*(18-width),128+8*(24-high)],
                               "uv_size": [width*8,(high-low)*8]}
        parts.append(part)
    parts.extend([
        box(0,15.3,-12.65,3.6,1.9,1.7,"ink"),
        box(0,14.8,-12.55,2.3,.5,1.25,"ink"),
        box(-.55,16.7,-13.55,1.35,.28,.2,"cuff"),
        box(0,23.8,-7,2.6,1.4,3,"plush",roll=-22),
        box(-1.3,23.7,-7.3,1.6,1,2.5,"gold",roll=26),
    ])
    return parts


def pendant():
    parts = [box(0,6,-8.7,.7,4,.65,"steel"),
             box(0,2.3,-9.4,3.6,3.6,.8,"brass"),
             box(0,2.65,-9.9,2.9,2.9,.45,"sun"),
             box(-.55,4.4,-10.17,.75,.65,.2,"shine")]
    for angle in range(0, 360, 45):
        ray = box(0,5.55,-9.45,.92,1.25,.65,"brass")
        ray.update(pivot=[0,4.1,-9.45], rotation=[0,0,angle])
        parts.append(ray)
    return parts


def hanging_pose():
    # The feet of the entity are three blocks (48 model units) below the roof.
    parts = [
        box(0,2,0,10,14,7,"plush"),
        box(0,5,-3.5,7,10,1,"gold"),
        box(0,4,-4,.75,9,.5,"ink"),
        box(0,2.4,0,11,2.2,7.6,"cuff"),
        box(0,2.6,-4,3,1.8,.7,"steel"),
        box(0,3,-4.4,2,.9,.3,"cuff"),
        box(0,.8,0,8,1.7,6,"seam"),
        box(-2,0,0,2,1,4,"rust",roll=18),
        box(1.2,.25,0,2,1,4,"paw",roll=-16),
    ]
    for i in range(6):
        parts.append(box(.15*(-1)**i,5+i*.65,-4.2,.6,.3,.3,"steel"))
    for s in (-1,1):
        # Shoulders behind the ears, with the forearms held up by two cuffs each.
        parts.extend([
            box(s*8.5,12.2,1,4.4,11,4.5,"plush",roll=s*57),
            box(s*15.5,16.6,1,3.8,10,4,"plush",roll=s*57),
            box(s*20,22,1,5.5,4.3,5,"paw",roll=s*18),
            box(s*18.8,21,-1.1,2,2.9,2,"rust",roll=-s*25),
        ])
        for i in (-1,0,1):
            parts.append(box(s*22.4,20.5+abs(i)*.5,1+i*1.7,1.9,4.1,1.55,"rust",roll=-s*21))
        # Buckles and long leather loops rising from the wrists and behind the head.
        for x, y in ((12,19.4), (17.7,23)):
            parts.append(box(s*x,y-.85,1,4.4,1.7,4.6,"cuff",roll=s*57))
            parts.append(box(s*x,y-.75,-1.4,1.6,1.5,.35,"steel",roll=s*57))
        for x, y, z, tilt in ((12,20,1,3), (17.7,24,1,10), (3,28,-2,5)):
            length = 48-y
            mid = s*(x + length*tilt/115)
            parts.append(box(mid,y-.3,z,1.1,length+.6,.85,"cuff",roll=s*tilt))
            parts.append(box(mid,y+length/2-1,z,1.55,2,1.1,"steel",roll=s*tilt))
            parts.append(box(mid,y+length/2-.55,z-.6,1,1.1,.2,"cuff",roll=s*tilt))
    return parts


def model():
    bones = []

    def bone(name, parent, pivot, *parts):
        data = {"name": name, "pivot": pivot, "cubes": list(parts)}
        if parent:
            data["parent"] = parent
        bones.append(data)
        return data["cubes"]

    # The strapped end of the plush trails on the floor behind the shoulders.
    bone("body", None, [0,6,2])
    bone("suspended", "body", [0,0,0], *hanging_pose())
    bone("crawler", "body", [0,6,2],
         box(0,2.6,3,11,8,16,"plush",pitch=-17),
         box(0,3.9,-2.5,14,7,7,"rust"),
         box(0,2,-5.9,9,8,3,"gold"),
         box(0,2,-7.5,.8,7,.45,"cuff"),
         box(0,.25,10,11.7,7.1,2.2,"cuff",pitch=-17),
         box(0,.15,11,9,5.6,2.1,"seam"),
         box(0,5.8,11,3,1.2,1.8,"steel"))
    bone("sun", "body", [0,8,-8.7], *pendant())
    bone("head", "body", [0,16,-6], *head())
    for side, s in (("right",-1),("left",1)):
        bone(side+"_ear", "head", [s*6,22,-6],
             box(s*7,21,-6,4.2,3.4,5,"rust",roll=s*19),
             box(s*9,17,-6.5,3.9,6,5.5,"paw",roll=-s*17),
             box(s*9.8,10,-7,3.9,8,5.2,"rust"),
             box(s*9.8,8.8,-7,2.8,1.2,4.2,"paw"))
        bone(side+"_arm", "crawler", [s*6,9,-2],
             box(s*7,7,-2,4.4,4.6,5.3,"plush"),
             box(s*9.2,3.3,-2,4,6,4.3,"plush",roll=-s*39),
             box(s*11,2.4,-2.2,4.3,4.5,4.5,"rust"))
        forearm = bone(side+"_forearm", side+"_arm", [s*11,4.5,-2.5],
             box(s*11,1.3,-6.2,3.5,4,8.4,"plush",pitch=14),
             box(s*11,1.5,-4.9,4,4.5,1.45,"cuff",pitch=14),
             box(s*11,.65,-8.2,4,4.5,1.55,"cuff",pitch=14),
             box(s*12.95,2.4,-8.2,.34,1.6,1.9,"steel",pitch=14),
             box(s*13.14,2.85,-8.2,.12,.8,1.1,"cuff",pitch=14))
        for k in range(4):
            forearm.append(box(s*(9.75+.82*k),4.25,-9.6,.28,.38,.92,"ink",pitch=14))
        hand = bone(side+"_paw", side+"_forearm", [s*11,2,-10],
                    box(s*11,.3,-11.6,5.6,3.2,4.5,"paw"),
                    box(s*11,1.9,-11.7,3.6,1.8,3,"rust"),
                    box(s*7.9,.5,-12,1.7,1.9,3,"rust",roll=-s*20))
        for i in (-1,0,1):
            z = -14.5 + abs(i)*.65
            hand.append(box(s*11+i*2,0,z,1.8,2.15,3.6,"paw"))
            hand.append(box(s*11+i*2,.12,z-1.55,1.4,1.5,1,"rust"))
            hand.append(box(s*11+i*2,.34,z-2.1,1.05,1,.2,"pad"))
    return bones


if __name__ == "__main__":
    texture()
    description = {"identifier":"geometry.poppy_playtime_kit.dogday",
                   "texture_width":256, "texture_height":256,
                   "visible_bounds_width":4, "visible_bounds_height":4,
                   "visible_bounds_offset":[0,1.5,0]}
    geo = {"format_version":"1.12.0",
           "minecraft:geometry":[{"description":description, "bones":model()}]}
    (RP / "models/entity/dogday.geo.json").write_text(json.dumps(geo, indent=2)+"\n")
