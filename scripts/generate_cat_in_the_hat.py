"""Rebuild the Deep Down Secrets Cat's Bedrock geometry and fitted skin (Pillow)."""
import json
import math
from pathlib import Path
import random

from PIL import Image, ImageDraw

RP = Path(__file__).resolve().parents[1] / "deep_down_secrets_rp"
ATLAS_SIZE = 512

# Midtones for the plush suit, felt, satin ribbon, and kid gloves.
COLORS = {
    "fur": (39, 38, 43), "cheek": (76, 67, 68), "cream": (230, 213, 186),
    "face": (199, 173, 151), "nose": (63, 39, 36), "ear": (177, 130, 122),
    "red": (187, 35, 36), "fold": (143, 24, 30), "felt": (245, 234, 207),
    "glove": (244, 226, 211), "whisker": (107, 94, 88),
}


def portrait(image):
    """Paint almond-shaped eyes, expressive brows and tapering tabby stripes."""
    art = Image.new("RGBA", (48, 32))
    pen = ImageDraw.Draw(art)
    pen.polygon([(0, 0), (11, 0), (6, 4), (4, 8), (0, 9)], fill="#696065")
    pen.polygon([(48, 0), (36, 0), (42, 4), (44, 8), (48, 9)], fill="#696065")
    for right in (False, True):
        def points(coords):
            return [(47-x if right else x, y + (1 if right else 0)) for x, y in coords]
        def shape(coords, color):
            pen.polygon(points(coords), fill=color)
        shape([(0, 10), (6, 12), (7, 14), (0, 13)], "#7b6966")
        shape([(0, 16), (8, 18), (4, 19), (0, 18)], "#8b736b")
        shape([(4, 9), (7, 5), (12, 4), (18, 6), (20, 8), (13, 7), (8, 7)], "#4b3937")
        shape([(5, 13), (9, 10), (14, 10), (18, 12), (20, 15), (14, 16), (9, 16)], "#55413c")
        shape([(7, 13), (10, 12), (15, 12), (18, 14), (13, 15), (9, 15)], "#f8e7cf")
        shape([(11, 12), (15, 12), (15, 15), (12, 15)], "#8d754c")
        shape([(12, 12), (14, 12), (14, 15), (12, 15)], "#2c2426")
        pen.point(points([(12, 12)])[0], fill="#fff9dc")
        shape([(5, 21), (10, 18), (16, 17), (19, 18), (12, 20), (7, 23)], "#d9bda3")
    pen.line([(22, 12), (21, 17), (20, 20)], fill="#ba9985")
    image.paste(art.resize(image.size, Image.Resampling.NEAREST), mask=art.getchannel("A").resize(image.size, Image.Resampling.NEAREST))


def skin(width, height, material, face, origin, size, detail, rng):
    tile = Image.new("RGB", (width, height))
    pixels = tile.load()
    for v in range(height):
        t = (v + 0.5) / height
        for u in range(width):
            s = (u + 0.5) / width
            base = COLORS[material]
            if detail == "bib" and face in ("north", "up", "down"):
                x = origin[0] + s * size[0]
                y = origin[1] + (1 - t) * size[1]
                z = origin[2]
                if face in ("up", "down"):
                    y = origin[1] + (size[1] if face == "up" else 0)
                    z += (1-t if face == "up" else t) * size[2]
                # A continuous pear-shaped patch across the chest and belly.
                radius = 4.15 * math.sqrt(max(0, 1 - ((y-17.7)/7.8)**2))
                edge = abs(x) - radius + .24 * math.sin(6*x + y*.9)
                if edge < 0 and z < -2.3:
                    base = COLORS["cream"] if edge < -.23 else (174, 156, 139)
            vertical = 1 - 2*t if face not in ("up", "down") else 0
            brushed = math.sin(u*1.5 + v*.33) * 2 if material in ("fur", "cheek", "cream") else 0
            shade = round(vertical*4 + brushed + rng.uniform(-3, 3))
            pixels[u, v] = tuple(max(0, min(255, c + shade)) for c in base)
    pen = ImageDraw.Draw(tile)
    if material in ("fur", "cream", "cheek", "face") and face not in ("up", "down"):
        for _ in range(width * height // 16):
            u, v = rng.randrange(width), rng.randrange(height)
            tone = rng.choice([-9, -6, 6, 9])
            color = tuple(max(0, min(255, c + tone)) for c in pixels[u, v])
            pen.line((u, v, u + rng.choice([-1, 0, 0, 1]), v + rng.randrange(1, 4)), fill=color)
    if face == "north":
        if detail == "portrait":
            portrait(tile)
        elif detail == "smile":
            pen.line([(0, height*.32), (width*.16, height*.56), (width*.50, height*.72),
                      (width*.82, height*.54), (width-1, height*.22)], fill="#795b54", width=1)
            pen.line([(width*.39, height*.81), (width*.62, height*.81)], fill="#bd8d7c")
        elif detail == "whisker_pad":
            for s, t in ((.25, .48), (.56, .35), (.71, .65)):
                pen.point((int(width*s), int(height*t)), fill="#95796e")
        elif detail == "ribbon":
            for t in (.22, .74):
                pen.line((width*.12, height*t, width*.88, height*(1-t)), fill="#9d2025")
        elif detail == "ear":
            pen.polygon([(width*.14, height*.85), (width*.50, height*.12),
                         (width*.84, height*.85)], fill=COLORS["ear"])
    return tile


def bedrock_angles(rotation):
    # Convert the artist-space right-hand rotations into Bedrock bind rotations.
    pitch, yaw, roll = rotation
    return [-pitch, yaw, -roll]


class Model:
    def __init__(self):
        self.bones = []
        self.atlas = Image.new("RGB", (ATLAS_SIZE, ATLAS_SIZE), (54, 46, 55))
        self.x = self.y = self.row_height = 0
        self.rng = random.Random(413)

    def bone(self, name, parent, pivot, rotation=None):
        b = {"name": name, "pivot": pivot}
        if parent:
            b["parent"] = parent
        if rotation:
            b["rotation"] = bedrock_angles(rotation)
        self.bones.append(b)
        return b

    def box(self, bone, center, size, material, detail=None, rotation=None, pivot=None):
        origin = [round(c - d/2, 3) for c, d in zip(center, size)]
        cube = {"origin": origin, "size": size, "uv": {}}
        if rotation:
            cube.update(pivot=pivot or center, rotation=bedrock_angles(rotation))
        bone.setdefault("cubes", []).append(cube)
        w, h, d = size
        for face, a, b in (("north", w, h), ("south", w, h), ("east", d, h),
                           ("west", d, h), ("up", w, d), ("down", w, d)):
            scale = 5 if detail in ("portrait", "smile", "whisker_pad") and face == "north" else 2.5
            width, height = max(1, round(a*scale)), max(1, round(b*scale))
            if self.x + width + 2 > ATLAS_SIZE:
                self.x = 0
                self.y += self.row_height
                self.row_height = 0
            if self.y + height + 2 > ATLAS_SIZE:
                raise ValueError("Cat skin exceeds atlas")
            tile = skin(width, height, material, face, origin, size, detail, self.rng)
            # Extruded borders prevent neighbouring UV islands bleeding together.
            self.atlas.paste(tile.resize((width+2, height+2), Image.Resampling.NEAREST), (self.x, self.y))
            self.atlas.paste(tile, (self.x+1, self.y+1))
            cube["uv"][face] = {"uv": [self.x+1, self.y+1], "uv_size": [width, height]}
            self.x += width + 2
            self.row_height = max(self.row_height, height + 2)

    def hat_ring(self, bone, y, width, height, depth, fabric):
        # Six diametric strips form a twelve-sided crown. Their end faces
        # meet edge-to-edge. Coplanar cap faces share one felt swatch.
        diameter = (width + depth) / 2
        chord = round(diameter * math.tan(math.pi / 12), 4)
        cap = None
        for angle in range(0, 180, 30):
            self.box(bone, [0, y, 0], [chord, height, diameter], fabric,
                     rotation=[0, angle, 0])
            faces = bone["cubes"][-1]["uv"]
            del faces["east"], faces["west"]
            if cap is None:
                cap = {"uv": faces["up"]["uv"], "uv_size": [1, 1]}
            faces["up"] = faces["down"] = cap

    def save(self):
        geo = {"format_version": "1.12.0", "minecraft:geometry": [{
            "description": {"identifier": "geometry.deep_down_secrets.cat_in_the_hat",
                            "texture_width": ATLAS_SIZE, "texture_height": ATLAS_SIZE,
                            "visible_bounds_width": 3, "visible_bounds_height": 3.5,
                            "visible_bounds_offset": [0, 1.35, 0]}, "bones": self.bones}]}
        model = RP / "models/entity/cat_in_the_hat.geo.json"
        texture = RP / "textures/entity/cat_in_the_hat.png"
        for path in (model, texture):
            path.parent.mkdir(parents=True, exist_ok=True)
        model.write_text(json.dumps(geo, indent=2) + "\n")
        self.atlas.save(texture)


def generate():
    m = Model()
    box = m.box
    m.bone("root", None, [0, 0, 0])
    body = m.bone("body", "root", [0, 12, 0])
    for y, w, h, d in [(12.7, 9.4, 4.4, 6.0), (16.3, 10.3, 5, 6.8),
                       (21, 9.8, 4.4, 6.2), (23.55, 8, 1.3, 5.2)]:
        box(body, [0, y, 0], [w, h, d], "fur", "bib")
    for sign, side in [(-1, "right"), (1, "left")]:
        x = sign * 2.5
        leg = m.bone(side+"_leg", "root", [x, 12.4, 0])
        box(leg, [x, 8.7, .15], [4.5, 7.7, 4.9], "fur")
        box(leg, [x+sign*1.7, 9.0, .25], [1.2, 4.1, 3.85], "fur", rotation=[0, 0, -sign*5])
        box(leg, [x, 3.3, .15], [3.8, 5.3, 4.1], "fur")
        box(leg, [x, 1.1, -.75], [4.3, 2.2, 6.15], "fur")
    # Raised, foreshortened pointing hand and a relaxed opposite hand.
    for sign, side, pointing in [(-1, "right", True), (1, "left", False)]:
        x = sign * 5.55
        arm = m.bone(side+"_arm", "body", [x, 22.6, 0])
        elbow_y = 17.8 if pointing else 16.3
        box(arm, [x, (23.5+elbow_y)/2, -.05], [3.5, 23.5-elbow_y, 4.05], "fur")
        box(arm, [x+sign*.18, 22.85, -.05], [2.95, 1.95, 3.65], "fur", rotation=[0, 0, -sign*14])
        fore = m.bone(side+"_forearm", arm["name"], [x, elbow_y+.25, 0])
        if pointing:
            box(fore, [x, 20.85, -2.5], [3.35, 3.45, 8.0], "fur", rotation=[45, 0, 0])
            wrist = m.bone("right_wrist", fore["name"], [x, 23.55, -5.25])
            box(wrist, [x, 23.55, -5.25], [2.55, 2.6, 1.25], "glove")
            box(wrist, [x+.1, 24, -6.18], [2.85, 2.55, 2.3], "glove")
            for i in range(3):
                box(wrist, [x-.91+i*.80, 23.76+.08*i, -7.30], [.74, 1.34, .72], "glove")
            index = m.bone("right_index", wrist["name"], [x+.55, 24.8, -6.63])
            box(index, [x+.55, 24.8, -7.93], [1.02, 1.03, 2.9], "glove")
            box(wrist, [x+1.35, 24, -6.43], [1, 1.15, 1.7], "glove", rotation=[0, -17, -12])
        else:
            box(fore, [x-.15, 16.25, -1.9], [3.25, 3.6, 4.6], "fur")
            box(fore, [x-.55, 16.6, -4.05], [2.5, 2.45, 1.2], "glove")
            box(fore, [x-.75, 16.95, -4.85], [2.8, 2.6, 1.85], "glove", rotation=[0, 0, -9])
            for i in range(3):
                box(fore, [x-1.47+i*.76, 16.6+.20*i, -5.72], [.70, 1.5, .65], "glove")
            box(fore, [x-1.8, 17.95, -5.05], [1.05, 1.65, 1.35], "glove", rotation=[0, 0, -22])
    # Locally pivoted sections carry the tail around the right hip.
    tail = m.bone("tail", "body", [0, 12.4, 2.5])
    box(tail, [-.6, 12.2, 4.45], [2.05, 2.2, 4.6], "fur")
    for x, y, z, length, thick, tilt in [(-3.1, 12.3, 6.15, 5.8, 2.15, -5),
            (-7.2, 13.3, 6.1, 3.65, 1.85, -25), (-9.65, 14.9, 6.05, 3.0, 1.5, -41),
            (-11.5, 15.9, 6, 2.25, 1.15, -10)]:
        box(tail, [x, y, z], [length, thick, thick], "fur", rotation=[0, 0, tilt])
    neck = m.bone("bow", "body", [0, 23.7, -2.8])
    box(neck, [0, 23.9, 0], [6.2, 1.25, 5.9], "fold")
    for sign in (-1, 1):
        box(neck, [sign*1.8, 23.25, -3.35], [3.25, 1.85, 1.25], "red", "ribbon", [0, 0, sign*18])
        box(neck, [sign*2.9, 23.6, -3.32], [1.5, 2.6, 1.15], "red", "ribbon", [0, 0, sign*10])
        box(neck, [sign*.95, 21.73, -3.5], [1.3, 2.9 if sign==1 else 2.3, .65],
            "red", rotation=[0, 0, sign*22])
    box(neck, [0, 23.25, -3.9], [1.65, 1.8, 1.35], "fold")
    head = m.bone("head", "body", [0, 24.4, 0])
    box(head, [0, 28.3, .1], [8.3, 6.9, 6.65], "cheek")
    box(head, [0, 28.35, -2.13], [7.45, 5.8, 2.7], "face", "portrait")
    box(head, [0, 25.55, -1.7], [6.45, 2.7, 4.8], "cream", "smile")
    for s in (-1, 1):
        for i, (length, rise) in enumerate([(2.7, 12), (3.15, 2), (2.4, -11)]):
            box(head, [s*(2.5+length/2), 26.52-i*.23, -3.9+i*.10],
                [length, .115, .13], "whisker", rotation=[0, 0, s*rise])
        box(head, [s*1.31, 26.4, -3.7], [2.73, 1.46, 1.7], "cream", "whisker_pad", [0, 0, s*5])
        for level, x, y, w in [(0, 3.85, 27.05, 2.1), (1, 4.3, 27.8, 1.9), (2, 4.55, 28.5, 1.6)]:
            box(head, [s*x, y, -1.4+level*.25], [w, .92, 3.1-level*.5],
                "cheek" if level else "cream", rotation=[0, 0, s*(14+level*4)])
        ear = m.bone(("left" if s==1 else "right")+"_ear", "head", [s*3.7, 30, 0])
        box(ear, [s*4.25, 30.9, -.1], [2.4, 2.3, 2.3], "fur", "ear", [0, 0, -s*25])
        box(ear, [s*4.96, 31.95, -.1], [1.15, 1.2, 1.55], "fur", rotation=[0, 0, -s*25])
    box(head, [0, 27.2, -4], [1.57, .85, 1.55], "nose")
    box(head, [0, 26.8, -4.05], [.78, .55, 1.26], "nose")
    hat = m.bone("hat", "head", [0, 31.5, 0], [0, 0, 6])
    m.hat_ring(hat, 31.7, 11, .72, 8.65, "felt")
    y = 32.06
    for width, h, depth, fabric in [(7.4, 1.96, 6.7, "red"), (7.15, 1.78, 6.5, "felt"),
            (7.15, 1.96, 6.5, "red"), (7.3, 1.78, 6.65, "felt"),
            (7.55, 1.76, 6.85, "red"), (7.12, .40, 6.4, "red")]:
        m.hat_ring(hat, round(y+h/2, 3), width, h, depth, fabric)
        y += h
    m.save()


if __name__ == "__main__":
    generate()
