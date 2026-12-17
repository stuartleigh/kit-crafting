# /// script
# dependencies = ["pillow"]
# ///
"""Build the Folklore Legends models and their pixel texture atlases.

Run with uv run scripts/generate_folklore_legends.py. Coordinates are in
sixteenths of a block. Boxes are centred on x/z and measured from the feet.
"""
import json
import re
from pathlib import Path
from random import Random

from PIL import Image, ImageColor

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT / "folklore_legends_rp"
SIZE = 256
SIDES = [(-1, "right"), (1, "left")]
PALETTE = {
    "black": "100e18", "cream": "fff3cf", "gold": "ffb526",
    "sun": "fff28c", "ember": "ff6c19", "fire": "e6320f", "flare": "ffda41",
    "bark": "793620", "sienna": "984628", "shade": "4b211c", "ivory": "fce4ac",
    "grass": "90ae35", "lime": "c9d744", "fern": "548330", "leaf": "285c35",
    "skin": "683725", "brown": "4a2522", "curl": "251720",
    "scarlet": "e3273b", "red": "bd1433", "wine": "831537", "coral": "fc5141",
    "teal": "155549", "jade": "328066", "moss": "549750",
    "belly": "c5d482", "ink": "112531", "mouth": "631e41", "tongue": "ba4560",
    "silver": "b1bdd5", "snow": "e6ecf6", "grey": "818eac",
    "cocoa": "553040", "robe": "844238", "trim": "bc643a", "amber": "b25316",
    "breeze": "92dfc4",
    "basalt": "2c1b25", "cinder": "50302e", "iron": "231926", "copper": "a45124",
    "lava": "f7490c", "blaze": "ff9812", "lemon": "ffdb32", "whitehot": "fffaae",
}
# The headless mule uses entity_emissive. Lower alpha means more light.
HEAT = {"lava": 80, "blaze": 36, "lemon": 18, "whitehot": 8}
INK = {"k": "black", "w": "cream", "i": "ivory", "y": "sun", "s": "shade",
       "g": "gold", "o": "ember", "a": "sienna"}

# Front panels are drawn at two texels per unit. Dots reveal the shaded base.
GUARDIAN = """
..o....gg....o..
..og...oo...go..
...o...gg...o...
.ss.oo....oo.ss.
..kkks....skkk..
.kkkkkk..kkkkkk.
.kgyyyk..kyyygk.
..oyyo.aa.oyyo..
.g....ass.....g.
..ogg..ss..ggo..
.o...ssssss...o.
...skkiiiikks...
....ssssssss....
.....o....o.....
......oggo......
.......oo.......
"""
SACI = """
kk..k......k..kk
k..............k
....aa..........
..kkk......kkk..
.k...k....k...k.
...ss......ss...
..wwkk....kkww..
..wwkg....gkww..
..ss...aa...ss..
.a....ass....a..
............kk..
...kkkiiiiiik...
....kwwwwwwk....
.....kkkkkk.....
.......aa.......
................
"""
CHEST = """
.o.....gg.....o.
.og....oo....go.
...og......go...
....og....go....
.g....oggo....g.
.oggo......oggo.
....og....go....
......oggo......
......o..o......
...og..gg..go...
.og..o....o..go.
.g....oggo....g.
....o......o....
..og..oggo..go..
.o...og..go...o.
....g......g....
"""


class Model:
    def __init__(self, name, emissive=False):
        self.name = name
        self.bones = {}
        self.skin = Image.new("RGBA" if emissive else "RGB", (SIZE, SIZE), "#26192a")
        self.tiles = {}
        self.x = self.y = self.row = 0
        self.random = Random(name)
        self.bone("root", None, 0, 0, 0)

    def bone(self, name, parent, x, y, z):
        bone = {"name": name, "pivot": [x, y, z]}
        if parent:
            bone["parent"] = parent
        self.bones[name] = bone

    def tile(self, color, w, h, panel=None):
        w, h = max(1, round(w*2)), max(1, round(h*2))
        # Share a few sizes of luminous swatch across the tapered flame tips.
        if color in HEAT:
            w, h = min(w, 6), min(h, 6)
        key = color, w, h, panel
        if key in self.tiles:
            return self.tiles[key]
        rows = panel.strip().splitlines() if panel else ["."*w]*h
        assert len(rows) == h and all(len(row) == w for row in rows), rows
        if self.x + w + 2 > SIZE:
            self.y += self.row
            self.x = self.row = 0
        if self.y + h + 2 > SIZE:
            raise ValueError("Texture atlas full")
        tile = Image.new(self.skin.mode, (w, h))
        for j, row in enumerate(rows):
            for i, mark in enumerate(row):
                material = color if mark == "." else INK[mark]
                rgb = ImageColor.getrgb("#" + PALETTE[material])
                # Lighter top edges, dark hems and small clusters of pigment.
                light = self.random.choice([-.06, -.025, 0, .025, .055])
                if h > 3:
                    light += .09 - .16*j/h - .09*(j == h-1)
                if w > 4 and i in (0, w-1):
                    light -= .07
                pixel = tuple(min(255, round(c*(1+light))) for c in rgb)
                if tile.mode == "RGBA":
                    pixel += (HEAT.get(material, 255),)
                tile.putpixel((i, j), pixel)
        if color in ("basalt", "cinder") and min(w, h) >= 8:
            self.fissures(tile)
        x, y = self.x+1, self.y+1
        self.skin.paste(tile.resize((w+2, h+2), Image.Resampling.NEAREST), (x-1, y-1))
        self.skin.paste(tile, (x, y))
        self.x += w+2
        self.row = max(self.row, h+2)
        self.tiles[key] = {"uv": [x, y], "uv_size": [w, h]}
        return self.tiles[key]

    def fissures(self, tile):
        """Branching, one-texel seams with hotter cores on the mule's coat."""
        w, h = tile.size
        for _ in range(max(1, w*h//175)):
            x, y = self.random.randrange(w), self.random.randrange(h)
            dx = self.random.choice([-1, 1])
            for step in range(min(w, h)):
                if not (0 <= x < w and 0 <= y < h):
                    break
                tile.putpixel((x, y), self.random.choice([
                    (172, 52, 10, 125), (239, 82, 7, 75), (255, 145, 22, 40)]))
                if step == 3 and 1 <= x < w-1 and y+1 < h:
                    tile.putpixel((x-dx, y+1), (225, 70, 6, 85))
                x += self.random.choice([0, dx, dx])
                y += self.random.choice([0, 1, 1])

    def box(self, bone, color, x, y, z, w, h, d, panel=None, tilt=None):
        uv = {"north": self.tile(color, w, h, panel), "south": self.tile(color, w, h),
              "west": self.tile(color, d, h), "east": self.tile(color, d, h),
              "up": self.tile(color, w, d), "down": self.tile(color, w, d)}
        cube = {"origin": [round(x-w/2, 3), y, round(z-d/2, 3)], "size": [w, h, d], "uv": uv}
        if tilt:
            cube.update(pivot=[x, y+h/2, z], rotation=tilt)
        self.bones[bone].setdefault("cubes", []).append(cube)

    def save(self):
        desc = {"identifier": "geometry.folklore_legends."+self.name,
                "texture_width": SIZE, "texture_height": SIZE,
                "visible_bounds_width": 4, "visible_bounds_height": 4,
                "visible_bounds_offset": [0, 1.25, 0]}
        if self.name == "mula_sem_cabeca":
            desc.update(visible_bounds_width=5, visible_bounds_height=5, visible_bounds_offset=[0, 1.75, 0])
        model = {"format_version": "1.12.0", "minecraft:geometry": [
            {"description": desc, "bones": list(self.bones.values())}]}
        geo = RP / f"models/entity/folklore_legends/{self.name}.geo.json"
        skin = RP / f"textures/entity/folklore_legends/{self.name}.png"
        for path in (geo, skin):
            path.parent.mkdir(parents=True, exist_ok=True)
        # Keep each cube together on a single line for easier geometry reviews.
        data = json.dumps(model, indent=2)
        data = re.sub(r'\{\s+"origin":.*?\n            \}',
                      lambda match: json.dumps(json.loads(match[0])), data, flags=re.S)
        geo.write_text(data + "\n")
        self.skin.save(skin, optimize=True)


def curupira():
    m = Model("curupira")
    box = m.box
    m.bone("body", "root", 0, 12, 0)
    box("body", "bark", 0, 11, 0, 6, 6, 4)
    box("body", "sienna", 0, 15, 0, 8, 8, 4.5, CHEST)
    for s, side in SIDES:
        leg, arm = side+"_leg", side+"_arm"
        m.bone(leg, "root", s*1.8, 12, 0)
        box(leg, "bark", s*1.8, 1, 0, 3.3, 11, 3.5)
        # He walks forward with his toes pointing behind him (+Z).
        box(leg, "sienna", s*1.8, 0, 1.25, 3.4, 2, 5.8)
        for j in range(3):
            box(leg, "gold", s*(.8+j), .3, 4.18, .8, .65, .4)
        for j in range(2):
            box(leg, "ember", s*1.8, 3+j*2, 0, 3.4, .55, 3.6, tilt=[0, 0, -s*16])
        m.bone(arm, "body", s*5.6, 21.5, 0)
        box(arm, "sienna", s*5.7, 12, 0, 3.2, 10.6, 3.6)
        box(arm, "bark", s*5.7, 10.8, -.25, 3.3, 2.8, 3.8)
        for j, col in enumerate(("gold", "ember", "gold", "ember")):
            box(arm, col, s*5.7, 14+j*2, 0, 3.35, .65, 3.75, tilt=[0, 0, s*14])
        box("body", "shade", s*2.35, 21.75, -2.31, 3.2, .6, .5, tilt=[0, 0, -22*s])
        for j in range(3):
            box("body", "ivory", s*(.6+j), 20.7+j*.51, -2.55, .68, .83, .6)
    box("body", "gold", 0, 19.8, -2.6, 1.35, 1.35, .55, tilt=[0, 0, -45])
    box("body", "leaf", 0, 9, 0, 8, 4, 5.3)
    for s, _ in SIDES:
        for j, col in enumerate(("fern", "grass", "lime", "grass", "fern", "leaf", "grass")):
            box("body", col, (j-3)*1.33, 7+j%3*.52, s*2.85, 1.35, 5, .7,
                tilt=[s*10, 0, (3-j)*3])
        box("body", "fern", s*4.2, 8, 0, 1.2, 4.5, 5, tilt=[0, 0, -s*12])
    box("body", "lime", 0, 12, 0, 8.5, 1.3, 6.1)
    m.bone("head", "body", 0, 23, 0)
    box("head", "bark", 0, 22.8, 0, 8, 8, 7.6, GUARDIAN)
    for s, _ in SIDES:
        box("head", "sun", s*1.75, 27.12, -3.84, 1.6, .66, .22)
        box("head", "cream", s*1.5, 27.18, -3.96, .65, .56, .14)
        box("head", "sienna", s*4.3, 25.6, -.2, 1.25, 2.45, 1.5, tilt=[0, 0, s*22])
        box("head", "gold", s*4.45, 25.1, -.4, .85, 1.05, .85)
    m.bone("flames", "head", 0, 29.7, 0)
    box("flames", "fire", 0, 29.7, 0, 8.6, 2.6, 8)
    for i, (x, z, height) in enumerate([(-3, -2.8, 5), (0, -2.8, 6), (3, -2.8, 4),
                                        (-3.4, .2, 8), (.1, .2, 11), (3.4, .2, 6),
                                        (-2.7, 3, 5), (.2, 3, 8), (2.7, 3, 7)]):
        for j, col in enumerate(("ember", "gold", "flare", "sun")):
            width = (3.1, 2.6, 1.75, .95)[j]
            box("flames", col, x+.16*j*j, 30.6+height*j/4-(i%3)*.25, z+.4*j,
                width, height/4+.32, width, tilt=[-9, 0, 4+j*5])
        if i in (0, 3, 4, 8):
            box("flames", "sun", x+2.5, 30.1+height, z+1.55, .65, 1.55, .7, tilt=[-7, 0, 26])
    return m


def saci():
    m = Model("saci")
    box = m.box
    m.bone("leg", "root", 0, 10, 0)
    box("leg", "skin", 0, 1, 0, 3.7, 9.8, 3.7)
    box("leg", "skin", 0, 0, -1, 4, 1.8, 5.7)
    m.bone("body", "root", 0, 10, 0)
    box("body", "skin", 0, 9.5, 0, 6.3, 8.5, 4)
    box("body", "wine", 0, 7.2, 0, 6.6, 3.1, 4.6)
    box("body", "red", 0, 9, 0, 7, 1.9, 4.9)
    box("body", "scarlet", 0, 9.6, -.15, 7.15, .83, 5, tilt=[0, 0, -6])
    box("body", "coral", 2.7, 8.9, -2, 2, 1.7, 1.8)
    m.bone("sash", "body", 3, 9.6, -1)
    for i, col in enumerate(("scarlet", "red", "scarlet", "coral")):
        box("sash", col, 3.8+1.26*i, 7.1-.94*i, -1.55+i*.86, 2.1, 2.4-i*.29, 1.4,
            tilt=[0, 0, 23])
    for s, side in SIDES:
        arm = side+"_arm"
        m.bone(arm, "body", s*4.4, 17, 0)
        box(arm, "skin", s*4.55, 10, 0, 2.7, 7.9, 2.85)
        box(arm, "skin", s*4.55, 8.5, -.2, 2.95, 2.3, 3)
        box(arm, "gold", s*4.55, 10.6, 0, 2.87, .6, 3.02)
    m.bone("head", "body", 0, 18, 0)
    box("head", "skin", 0, 17.8, 0, 8, 8, 7.6, SACI)
    box("head", "curl", 0, 20, 2.5, 8.25, 5, 3.1)
    for s, _ in SIDES:
        box("head", "curl", s*3.76, 22.3, 0, 1.15, 3, 7.75)
        box("head", "skin", s*4.12, 20.15, -.5, 1.5, 2.1, 1.6)
    # Carved wooden pipe at the corner of the grin.
    box("head", "ivory", -3.58, 19.92, -4.33, 4.4, .34, .4, tilt=[0, -15, -5])
    box("head", "brown", -5.83, 19.38, -4.95, 1.46, 1.58, 1.46)
    box("head", "trim", -5.83, 20.78, -4.95, 1.68, .57, 1.68)
    box("head", "black", -5.83, 21.34, -4.95, 1.12, .05, 1.12)
    box("head", "red", 0, 24.1, 0, 9.3, 2.2, 8.7)
    box("head", "scarlet", 0, 25.8, 0, 9.15, .72, 8.65)
    m.bone("cap", "head", 0, 26, 0)
    for j, col in enumerate(("scarlet", "scarlet", "red", "red", "scarlet")):
        box("cap", col, -.26*j*j, 26.2+1.18*j-.11*j*j, .41*j, 8.45-1.56*j,
            1.8, 8-1.5*j, tilt=[0, 0, -j*10])
    box("cap", "scarlet", -5.22, 29.3, 1.87, 1.7, 1.35, 1.68, tilt=[0, 0, -28])
    box("cap", "coral", -6.2, 30.1, 2.2, .95, 1.65, 1.05, tilt=[0, 0, -34])
    # Two broken arcs of wind and the leaves caught in them.
    m.bone("wind", "root", 0, 0, 0)
    for s, _ in SIDES:
        box("wind", "breeze", s*5.7, 2, 0, .38, .4, 4)
        box("wind", "breeze", s*4.85, 2.4, s*3, .4, .46, 2.6, tilt=[0, -33, 0])
        box("wind", "lime", s*3.25, 3.2, s*4.6, 1.75, .65, 1, tilt=[20, 35, 22])
        box("wind", "fern", s*-3, .7, s*4.4, 1.45, .6, .9, tilt=[0, -30, -19])
    return m


def cuca():
    m = Model("cuca")
    box = m.box
    m.bone("body", "root", 0, 11, 0)
    box("body", "robe", 0, 9, .4, 10, 14, 6)
    box("body", "cocoa", 0, 4.7, .6, 11.2, 6.1, 7.2)
    box("body", "trim", 0, 5, .6, 11.35, 1, 7.35)
    box("body", "teal", 0, 11, -.75, 6.5, 12.8, 5.2)
    for i in range(5):
        box("body", "belly", 0, 12+i*2.15, -3.25, 4.3+.6*(i%2), 1.9, 1)
    box("body", "cocoa", 0, 10.1, .25, 11, 2.25, 7.6)
    box("body", "gold", 0, 10, -3.8, 2.6, 2.5, .85)
    box("body", "jade", 0, 10.5, -4.25, 1.5, 1.5, .4)
    m.bone("tail", "root", 0, 7, 3)
    for i in range(5):
        box("tail", "jade", 0, 4-.86*i, 4.5+3*i, 6-i, 5-i*.82, 4)
        box("tail", "teal", 0, 8.7-1.68*i, 4.5+3*i, 2, 1.75-i*.23, 1.8)
    for s, side in SIDES:
        leg, arm = side+"_leg", side+"_arm"
        m.bone(leg, "root", s*2.6, 8, .2)
        box(leg, "teal", s*2.6, 1, 0, 4.4, 7, 4.5)
        box(leg, "jade", s*2.6, 0, -1.2, 4.65, 2.1, 6)
        m.bone(arm, "body", s*7.3, 21.5, .4)
        box(arm, "robe", s*7.35, 15.7, .4, 4.5, 7, 5.9)
        box(arm, "trim", s*7.35, 15.4, .4, 4.8, 1.45, 6.25)
        box(arm, "jade", s*7.35, 11.5, .4, 3.9, 4, 4.3)
        box(arm, "moss", s*7.35, 13.3, .4, 4, .65, 4.4)
        box(arm, "gold", s*7.35, 11.75, .4, 4.3, .9, 4.7)
        box(arm, "jade", s*7.35, 9, -.35, 4.1, 2.8, 4.75)
        for j in range(3):
            box(arm, "ivory", s*(6.1+j*1.25), 8, -2.2, .73, 1.8, 1.15)
            box(leg, "ivory", s*(1.2+j*1.4), .1, -4.5, .95, .83, 1.5)
    # The gourd turns independently at the wrist when Cuca brews.
    m.bone("gourd", "left_arm", 7.35, 11, -2.5)
    box("gourd", "amber", 7.35, 10, -4, 1.55, 2, 3.6)
    box("gourd", "gold", 7.35, 10, -5.55, 2.1, 2, 1.2)
    box("gourd", "amber", 7.35, 9.1, -7.2, 3.7, 3.8, 3.2)
    box("gourd", "gold", 7.35, 9, -7.6, 3.9, 4, .85)
    box("gourd", "trim", 7.35, 9.7, -9.25, 2.65, 2.65, 1.25)
    box("gourd", "gold", 7.35, 10, -9.9, 1.75, 1.95, .3)
    m.bone("head", "body", 0, 23, 0)
    box("head", "teal", 0, 23, -1, 10, 9, 8.5)
    box("head", "jade", 0, 25.5, -5.75, 9, 5, 2.1)
    box("head", "jade", 0, 25.1, -8.8, 8.4, 2.65, 6.6)
    box("head", "moss", 0, 27.45, -10.9, 8.6, .95, 2.8)
    box("head", "mouth", 0, 23.65, -8.2, 7.9, 1.55, 6.9)
    m.bone("jaw", "head", 0, 24.6, -5)
    box("jaw", "belly", 0, 22.45, -8.35, 8, 1.35, 7.1)
    box("jaw", "tongue", 0, 23.75, -9, 6.5, .45, 5.9)
    for s, _ in SIDES:
        box("head", "teal", s*2.4, 28.15, -11.3, 1.7, .7, 1.55)
        box("head", "ink", s*2.4, 28.48, -11.62, .9, .5, 1.1)
        box("head", "ink", s*2.45, 27.8, -6.65, 3.65, 2.8, 1)
        box("head", "flare", s*2.45, 28, -7.1, 3.02, 2.25, .65)
        box("head", "black", s*2.25, 28, -7.46, .76, 2.25, .25)
        box("head", "cream", s*2.68, 29.3, -7.6, .58, .58, .25)
        box("head", "moss", s*2.52, 30.05, -6.42, 4.15, 1.3, 2.6, tilt=[0, 0, -s*14])
        for j in range(2):
            box("head", "ivory", s*(.82+2.32*j), 24.15-.55*j, -12, .88, 1.25+.55*j, .68)
            box("jaw", "cream", s*(1.87+j*1.86), 23.45, -11.87, .69, .93, .68)
        for j in range(3):
            box("head", "ivory", s*4.02, 24.15, -6.7-1.65*j, .73, 1.25, .73)
        box("head", "gold", s*5.45, 24.5, -4.1, .95, 2, 1)
    box("head", "silver", 0, 31.55, -.2, 11, 2, 9.8)
    box("head", "snow", 0, 32.9, -.1, 8, 1.4, 8)
    box("head", "grey", 0, 22, 3.65, 10.85, 10.8, 2.75)
    for s, side in SIDES:
        hair = side+"_hair"
        m.bone(hair, "head", s*5.5, 32, 0)
        for j, col in enumerate(("snow", "silver", "grey", "silver", "snow", "silver")):
            x, z = s*(5.32+.37*(j%3)), j*1.75-4.35
            low = 20.5-(j*7%5)
            box(hair, col, x, low, z, 1.85, 32.8-low, 1.95, tilt=[0, 0, -s*5])
            box(hair, col, x+s*1.1, low-1.9, z, 1.6, 2.6, 1.8, tilt=[0, 0, -s*21])
        box(hair, "snow", s*3, 31.6, -5.4, 5.25, 1.65, 1.45, tilt=[0, 0, -s*10])
    return m


def mule_leg(m, sign, side, front):
    """Separate shoulder/hip, knee/hock and hoof pivots for each leg."""
    box = m.box
    name = ("fore_" if front else "hind_") + side
    knee, hoof = name + "_knee", name + "_hoof"
    x, z = sign*4.1, -9 if front else 9
    joint = z + (0 if front else 1.5)
    m.bone(name, "body" if front else "root", x, 19, z)
    box(name, "cinder", x, 13, z, 4.9, 10, 6 if front else 7.5, tilt=[-9 if front else 12, 0, 0])
    box(name, "basalt", x, 8.2, (joint+z)/2, 3.8, 7.2, 4.15, tilt=[0 if front else 16, 0, 0])
    m.bone(knee, name, x, 8.8, joint)
    box(knee, "iron", x, 7.5, joint, 4.15, 2.65, 4.6)
    box(knee, "cinder", x, 2.5, joint, 3, 5.6, 3.3)
    box(knee, "copper", x, 6.8, joint, 3.8, .85, 4)
    box(knee, "iron", x, 4, joint, 3.8, 2.8, 4.15)
    box(knee, "blaze", x, 4.3, joint, 3.9, .48, 4.26)
    box(knee, "copper", x, 5.3, joint-2.4, 1.6, 1.6, 2.25, tilt=[-24, 0, 0])
    box(knee, "lemon", x, 6.05, joint-3.45, .8, .85, .95, tilt=[-24, 0, 0])
    m.bone(hoof, knee, x, 3.2, joint)
    for y, width, height, color in [(2.5, 3.4, 1.55, "lava"), (1.45, 3.9, 1.25, "blaze"),
                                     (.48, 4.4, 1, "lemon"), (0, 4.55, .5, "whitehot")]:
        box(hoof, color, x, y, joint-.65+y*.2, width, height, width+1.05)


def mula_sem_cabeca():
    m = Model("mula_sem_cabeca", emissive=True)
    box = m.box
    # The trunk rears about the hips so both back hooves stay planted.
    m.bone("body", "root", 0, 19, 9)
    box("body", "basalt", 0, 14.5, 0, 11.6, 10.8, 24)
    box("body", "cinder", 0, 15.6, 9, 12.6, 10.7, 9)
    box("body", "cinder", 0, 15.4, -8.6, 12.3, 11, 9.2)
    box("body", "basalt", 0, 16, -12.65, 9, 9.3, 3, tilt=[-12, 0, 0])
    box("body", "iron", 0, 13.4, -.5, 9.4, 3, 15)
    box("body", "iron", 0, 24.8, 0, 6.7, 1.25, 18)
    for sign, side in SIDES:
        mule_leg(m, sign, side, True)
        mule_leg(m, sign, side, False)

    # Three tarnished collar plates with incandescent edges.
    m.bone("collar", "body", 0, 24, -9.5)
    for i in range(3):
        width, y, z = 12-i*1.35, 23.6+2.32*i, -10.5-i*1.3
        box("collar", "iron", 0, y, z, width, 3.7, width-.4, tilt=[26, 0, 0])
        box("collar", "copper", 0, y+1.8, z-.25, width+.45, 1.3, width, tilt=[26, 0, 0])
        box("collar", "blaze", 0, y+2.8, z-.74, width+.25, .45, width-.15, tilt=[26, 0, 0])
    for sign, _ in SIDES:
        box("collar", "copper", sign*6.1, 24.8, -11.8, .7, 2.1, 2.1, tilt=[45, 0, 0])
        box("collar", "lemon", sign*6.5, 25.3, -11.8, .4, 1.1, 1.1, tilt=[45, 0, 0])

    # No solid head. A white-hot core and swept ribbons form the apparition.
    m.bone("flame", "collar", 0, 30, -14)
    box("flame", "blaze", 0, 29, -14, 7.3, 8, 7.4, tilt=[19, 0, 0])
    box("flame", "lemon", 0, 32, -15.3, 8.2, 6.5, 8, tilt=[-9, 0, 0])
    box("flame", "whitehot", 0, 32.3, -18.95, 2.5, 5.8, 1.9)
    box("flame", "lemon", 0, 36, -17.5, 5.8, 4.5, 4, tilt=[-20, 0, 0])
    for sign, _ in SIDES:
        box("flame", "whitehot", sign*3.8, 34, -17, 1.35, 1.55, 4.9, tilt=[-24, 0, 0])
        box("flame", "blaze", sign*3.85, 36, -16.6, 1.6, 1.4, 5.6, tilt=[-24, 0, 0])
    for i, (z, y, width, length) in enumerate([(-12, 36.6, 8, 10), (-5, 37.2, 6, 9),
                                               (1.7, 36.1, 4.8, 8), (8, 35.4, 3, 6.7),
                                               (13, 36.3, 1.6, 4.8)]):
        bone = "plume_" + str(i)
        m.bone(bone, "flame" if i == 0 else "plume_" + str(i-1), 0, y, z-length/2)
        for k, color in enumerate(("lava", "blaze", "lemon")):
            if i+k > 4:
                continue
            box(bone, color, 0, y+width*(.3-.26*k), z-k*.85, width+.25*k,
                width*.46, length+.45, tilt=[(14, -7, -13, 6, 24)[i], 0, 0])
        if i < 4:
            # Stagger the fire tips so the plume reads as flowing fire in profile.
            for s, _ in SIDES:
                lift = (3, 1.4, 2.3, 1.1)[i] + s*.55
                box(bone, "blaze", s*width*.34, y+width*.38, z+s*1.8,
                    width*.44, lift+1.7, 2.75, tilt=[-43, 0, 0])
                box(bone, "lemon", s*width*.45, y+width*.29, z+s*1.8-1,
                    width*.25, lift+1, 1.6, tilt=[-47, 0, 0])
                box(bone, "whitehot", s*width*.59, y+width*.04, z-1,
                    .8, 1, length*.61, tilt=[14-i*6, 0, 0])
                box(bone, "lava", s*(width*.42), y+width*.57+lift+.85,
                    z+2+s*1.8, .86, 1.2, .92, tilt=[-40, 0, 0])
        box(bone, "lemon", 1-i*.4, y+width+1.6, z+2, .82, .86, 1.3)
    m.bone("tail", "body", 0, 23, 12)
    box("tail", "iron", 0, 20.8, 15, 4.1, 4.5, 6, tilt=[12, 0, 0])
    for i, (z, y, pitch) in enumerate([(18, 21, -10), (21.8, 19.2, -32),
                                       (25.4, 17.3, -19), (29, 17, 9)]):
        bone = "tail_tip" if i >= 2 else "tail"
        if i == 2:
            m.bone(bone, "tail", 0, 19, 23)
        box(bone, "cinder", 0, y-1.5, z, 4-i*.65, 4.65-i*.8, 5, tilt=[pitch, 0, 0])
        box(bone, "lava", 0, y+.85-i*.42, z, 4.2-i*.65, 1.3, 5.2, tilt=[pitch, 0, 0])
        box(bone, "blaze", 0, y+1.85-i*.5, z, 3.9-i*.65, .8, 5.1, tilt=[pitch, 0, 0])
    return m


if __name__ == "__main__":
    for create in (curupira, saci, cuca, mula_sem_cabeca):
        create().save()
