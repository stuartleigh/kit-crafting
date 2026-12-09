"""Fit Kit's photographed marker artwork to three editable Bedrock models.

Usage: python scripts/generate_horror_server.py portrait.jpg
Supply the full, upright IMG_3618 photograph (HEIC can be decoded to JPEG
with heif-convert). Requires Pillow. All coordinates below refer to the
same cropped reference frame, independent of the input photo's resolution.
"""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps, ImageStat

RP = Path(__file__).resolve().parents[1] / "horror_server_rp"
ATLAS = 512
FACES = ("north", "south", "west", "east", "up", "down")

# Small interior samples of Kit's marker strokes for surfaces hidden in the sketch.
SWATCH = {
    "charcoal": (95, 261, 128, 296), "ivory": (190, 269, 235, 313),
    "red": (463, 406, 506, 453), "teal": (408, 224, 449, 258),
    "hair": (769, 119, 798, 151), "hat": (224, 31, 239, 35),
}


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n")


class Artwork:
    def __init__(self, path):
        with Image.open(path) as photo:
            # Work at twice the tracing resolution to preserve fine lettering.
            portrait = ImageOps.exif_transpose(photo).convert("RGB")
            if abs(portrait.width / portrait.height - .75) > .01:
                raise ValueError("Expected the complete upright 3:4 photograph")
            self.image = portrait.resize((2400, 3200), Image.Resampling.LANCZOS).crop(
                (140, 1560, 2020, 2960))
        # Remove the warm cast of the room using the unmarked paper beside each row.
        for y in range(0, self.image.height, 8):
            paper_x = 1180 if y < 400 else 1240
            paper = self.image.crop((paper_x, y, paper_x + 20, y + 8))
            reference = ImageStat.Stat(paper).median
            band = self.image.crop((0, y, self.image.width, y + 8))
            channels = []
            for channel, neutral, target in zip(band.split(), reference, (239, 232, 216)):
                channels.append(channel.point(lambda c: min(255, round(target * (c / max(neutral, 1)) ** 1.45))))
            self.image.paste(Image.merge("RGB", channels), (0, y))

    def quad(self, corners, size):
        # Input points run clockwise from top left. Pillow expects TL, BL, BR, TR.
        ordered = [corners[i] for i in (0, 3, 2, 1)]
        sample = self.image.transform((size[0]*3, size[1]*3), Image.Transform.QUAD,
                                    tuple(2 * c for xy in ordered for c in xy),
                                    Image.Resampling.BICUBIC)
        return sample.resize(size, Image.Resampling.LANCZOS)

    def swatch(self, material, size):
        x, y, r, b = SWATCH[material]
        return self.quad([(x,y), (r,y), (r,b), (x,b)], size)


class Model:
    def __init__(self, name, art):
        self.name, self.art = name, art
        self.bones = []
        self.atlas = Image.new("RGB", (ATLAS, ATLAS), (50, 49, 53))
        self.x = self.y = self.row = 0
        self.swatches = {}

    def bone(self, name, parent, pivot):
        part = {"name": name, "pivot": pivot}
        if parent:
            part["parent"] = parent
        self.bones.append(part)
        return part

    def island(self, tile):
        w, h = tile.size
        if self.x + w + 2 > ATLAS:
            self.x, self.y, self.row = 0, self.y + self.row, 0
        if self.y + h + 2 > ATLAS:
            raise ValueError("Skin atlas overflow")
        x, y = self.x + 1, self.y + 1
        self.atlas.paste(tile.resize((w+2, h+2), Image.Resampling.NEAREST), (x-1, y-1))
        self.atlas.paste(tile, (x,y))
        self.x += w + 2
        self.row = max(self.row, h+2)
        return {"uv": [x,y], "uv_size": [w,h]}

    def box(self, bone, origin, size, material, front=None, roll=0, pivot=None):
        w,h,d = size
        uv = {}
        for face, a, b in zip(FACES, (w,w,d,d,w,w), (h,h,h,h,d,d)):
            if face == "north" and front is not None:
                uv[face] = self.island(front)
            else:
                # Reuse islands for matching dimensions and material.
                dims = (max(2, round(a*3)), max(2, round(b*3)))
                key = (material, dims)
                if key not in self.swatches:
                    self.swatches[key] = self.island(self.art.swatch(material, dims))
                uv[face] = self.swatches[key]
        cube = {"origin": [round(c,4) for c in origin],
                "size": [round(c,4) for c in size], "uv": uv}
        if roll:
            cube.update(rotation=[0,0,roll], pivot=pivot or bone["pivot"])
        bone.setdefault("cubes", []).append(cube)

    def panel(self, bone, origin, size, material, corners, roll=0):
        density = 11 if bone["name"] in ("body", "head") else 6
        tile = self.art.quad(corners, (round(size[0]*density), round(size[1]*density)))
        self.box(bone, origin, size, material, tile, roll)

    def save(self):
        geo = {"description": {"identifier": "geometry.horror_server."+self.name,
                               "texture_width": ATLAS, "texture_height": ATLAS,
                               "visible_bounds_width": 2.4, "visible_bounds_height": 3,
                               "visible_bounds_offset": [0,1.25,0]}, "bones": self.bones}
        write_json(RP / f"models/entity/horror_server/{self.name}.geo.json",
                   {"format_version": "1.12.0", "minecraft:geometry": [geo]})
        path = RP / f"textures/entity/horror_server/{self.name}.png"
        path.parent.mkdir(parents=True, exist_ok=True)
        self.atlas.save(path, optimize=True)


def silhouette(model, bone, outline, baseline, span, world_width, bottom, depth, material, step):
    """Extrude the hand-traced contour in narrow vertical sections.

    A column can contain two spans, preserving open spaces under hooked locks.
    Its front UVs are clipped from the same rectified painting as its neighbours.
    """
    x0,y0 = baseline
    dx,dy = span
    length = math.hypot(dx,dy)
    ux,uy = dx/length,dy/length
    scale = length/world_width

    def local(p):
        x,y = p[0]-x0,p[1]-y0
        return ((x*ux+y*uy)/scale, (x*uy-y*ux)/scale)

    def photo(x,y):
        return (x0+scale*(x*ux+y*uy), y0+scale*(x*uy-y*ux))

    contour = [local(p) for p in outline]
    xmin, xmax = min(x for x,y in contour), max(x for x,y in contour)
    ymin, ymax = min(y for x,y in contour), max(y for x,y in contour)
    columns = math.ceil((xmax-xmin)/step)
    levels = math.ceil((ymax-ymin)/step)
    mask = Image.new("1", (columns,levels))
    ImageDraw.Draw(mask).polygon([((x-xmin)/step,(ymax-y)/step) for x,y in contour], fill=1)
    # Batch equal neighbouring spans to keep the editable geometry compact.
    active = {}
    for col in range(columns+1):
        spans = []
        if col < columns:
            start = None
            for row in range(levels+1):
                filled = row < levels and mask.getpixel((col,row))
                if filled and start is None:
                    start = row
                if not filled and start is not None:
                    spans.append((start,row))
                    start = None
        for interval in list(active):
            if interval in spans:
                continue
            first = active.pop(interval)
            a,b = xmin+first*step,xmin+col*step
            top,base = (ymax-row*step for row in interval)
            mid = (a+b)/2
            # Recede at the tips to give the drawing a rounded side profile.
            reach = min(1,abs(mid)/(world_width*.72))
            thick = round(depth*(1-.55*reach**2),3)
            front = model.art.quad([photo(a,top),photo(b,top),photo(b,base),photo(a,base)],
                                   (max(2,round((b-a)*6)),max(2,round((top-base)*6))))
            # Discard photographed paper just outside the traced contour.
            # Pull the nearest ink colour inward on the silhouette's edge.
            ink = front.load()
            for v in range(front.height):
                for u in range(front.width):
                    r,g,blue = ink[u,v]
                    if material == "hair" and blue < r + 12:
                        ink[u,v] = model.art.image.getpixel((1560+u%12,258+v%16))
                    elif material == "charcoal" and min(r,g,blue) > 158:
                        ink[u,v] = (101,83,78)
            model.box(bone,[a,bottom+base,-thick/2], [b-a,top-base,thick],material,front)
            if material == "charcoal":
                # Carry the red and graphite bands around the sides of the crown.
                faces = bone["cubes"][-1]["uv"]
                faces["south"] = faces["north"]
                for side, col_index in (("west",0), ("east",front.width-1)):
                    stripe = front.crop((col_index,0,col_index+1,front.height))
                    faces[side] = model.island(stripe.resize((3,front.height)))
        for interval in spans:
            active.setdefault(interval,col)


def cat(art):
    m = Model("cat_in_the_hat",art)
    m.bone("root",None,[0,0,0])
    body = m.bone("body","root",[0,8.6,0])
    m.panel(body,[-4.45,8.5,-2.65],[8.9,16.55,5.3],"charcoal",
            [(151,211),(279,218),(275,538),(116,510)])
    for side, sign, leg_art, arm_art, hand_art in (
        ("right",-1,[(123,510),(160,523),(133,690),(84,683)],
         [(93,201),(146,215),(132,345),(45,325)],[(45,326),(131,346),(130,371),(32,355)]),
        ("left",1,[(236,538),(279,540),(256,682),(203,681)],
         [(286,224),(333,212),(341,348),(298,357)],[(299,357),(338,352),(341,384),(295,390)])):
        x = sign*3.05
        leg = m.bone(side+"_leg","root",[x,8.7,0])
        m.panel(leg,[x-1.42,0,-1.95],[2.84,8.72,3.9],"charcoal",leg_art)
        x = sign*5.83
        arm = m.bone(side+"_arm","body",[x,24.85,0])
        m.panel(arm,[x-1.48,18,-1.96],[2.96,6.97,3.92],"charcoal",arm_art,-sign*5)
        m.panel(arm,[x-1.45,16.48,-1.92],[2.9,1.52,3.84],"ivory",hand_art,-sign*5)
    head = m.bone("head","body",[0,24.95,0])
    m.panel(head,[-3.67,25,-2.45],[7.34,9.1,4.9],"charcoal",
            [(155,59),(271,44),(284,219),(150,215)])
    hat = m.bone("hat","head",[0,34,0])
    m.panel(hat,[-5,33.92,-3.15],[10,.43,6.3],"hat",
            [(118,55),(291,37),(292,44),(116,63)],-3)
    silhouette(m,hat,[(152,55),(160,41),(180,31),(204,22),(249,12),(253,18),
                      (248,23),(257,24),(253,31),(258,34),(255,41),(210,48),(154,59)],
               (211,49),(101,-14),5.9,34.15,4.9,"charcoal",.18)
    m.save()


THINGS = {
    1: dict(
        head=[(402,188),(531,176),(548,274),(402,304)],
        torso=[(406,300),(548,275),(581,500),(435,522)],
        legs=[[(437,519),(490,521),(503,623),(451,634)],
              [(538,506),(584,499),(606,602),(554,608)]],
        sleeves=[[(365,314),(406,300),(421,412),(372,424)],
                 [(549,279),(586,277),(600,393),(568,401)]],
        hands=[[(373,424),(422,414),(421,432),(386,450)],
               [(567,403),(600,394),(609,413),(572,416)]],
        mouth=(.365,.34,.785,.84), baseline=(467,183), span=(129,-12),
        hair=[(342,169),(351,127),(369,132),(367,114),(377,87),(407,92),
              (404,130),(427,143),(437,122),(468,120),(474,143),(487,141),
              (488,95),(527,94),(524,115),(511,117),(511,137),(542,133),
              (548,154),(531,157),(534,175),(502,183),(428,188),(374,197),
              (369,163)]),
    2: dict(
        head=[(724,177),(883,203),(875,304),(710,279)],
        torso=[(713,279),(875,305),(865,532),(699,507)],
        legs=[[(700,505),(763,518),(755,609),(697,600)],
              [(808,523),(867,531),(863,628),(806,615)]],
        sleeves=[[(676,273),(714,280),(705,404),(661,397)],
                 [(876,304),(913,313),(913,443),(871,434)]],
        hands=[[(661,400),(705,409),(704,425),(658,412)],
               [(873,439),(910,447),(905,466),(869,455)]],
        mouth=(.385,.48,.655,.9), baseline=(802,190), span=(159,26),
        hair=[(624,67),(632,47),(654,45),(681,54),(692,32),(716,33),
              (719,55),(747,57),(746,76),(770,85),(773,39),(793,39),
              (803,46),(803,71),(829,75),(834,93),(850,96),(854,66),
              (878,67),(892,71),(883,89),(880,116),(918,128),(919,151),
              (885,146),(880,165),(864,165),(870,178),(905,187),
              (904,204),(885,207),(852,199),(810,195),(725,177),
              (730,153),(697,144),(702,123),(677,120),(669,154),
              (661,167),(645,167),(634,161),(638,111),(646,102),
              (673,101),(680,77)])
}


def thing(number, art):
    spec = THINGS[number]
    m = Model(f"thing_{number}",art)
    m.bone("root",None,[0,0,0])
    hips, shoulder = 6.35,17.65
    body = m.bone("body","root",[0,hips,0])
    m.panel(body,[-4.12,hips,-2.18],[8.24,shoulder-hips,4.36],"red",spec["torso"])
    for i,(side,sign) in enumerate((("right",-1),("left",1))):
        x = sign*2.69
        leg = m.bone(side+"_leg","root",[x,hips,0])
        m.panel(leg,[x-1.43,0,-1.81],[2.86,hips,3.62],"red",spec["legs"][i])
        x = sign*5.33
        arm = m.bone(side+"_arm","body",[x,shoulder-.15,0])
        m.panel(arm,[x-1.24,11.53,-1.7],[2.48,6.14,3.4],"red",spec["sleeves"][i],-sign*3)
        m.panel(arm,[x-1.13,10.55,-1.6],[2.26,.98,3.2],"teal",spec["hands"][i],-sign*3)

    head = m.bone("head","body",[0,shoulder,0])
    w,h,d = (7.65,6.05,5.35) if number == 1 else (8.1,5.65,5.55)
    skin = art.quad(spec["head"],(96,72))
    # The pale mouth is recessed. Split its surrounding face into four rails
    # cut from one portrait so the eyes and marker strokes still align.
    l,t,r,b = spec["mouth"]
    for left,top,right,bottom,inset in [(0,0,1,t,0),(0,b,1,1,0),
            (0,t,l,b,0),(r,t,1,b,0),(l,t,r,b,.45)]:
        tile = skin.crop((round(left*96),round(top*72),round(right*96),round(bottom*72)))
        m.box(head,[(left-.5)*w,shoulder+(1-bottom)*h,-d/2+inset],
              [(right-left)*w,(bottom-top)*h,d-inset],"teal",tile)
    hair = m.bone("hair","head",[0,shoulder+h,0])
    silhouette(m,hair,spec["hair"],spec["baseline"],spec["span"],w,
               shoulder+h-.10,d+.84,"hair",.28)
    m.save()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    art = Artwork(parser.parse_args().photo)
    cat(art)
    for number in THINGS:
        thing(number,art)
