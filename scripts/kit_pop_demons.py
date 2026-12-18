"""Build the three Jelly-inspired concert demons, their UV atlases and model lineup."""

import json
from math import cos, radians, sin
from random import Random

from PIL import Image, ImageColor, ImageDraw, ImageFont

KINDS = ("feedback", "static", "bass_drop")
HAIR, LOCK, EDGE = "0e0c31", "19164a", "322875"
INK, PINK, WHITE = "241143", "ff4fac", "fff7ff"


def rgb(code, value=1):
    return tuple(min(255, round(value * c)) for c in ImageColor.getrgb("#" + code))


def face(kind):
    """Eyes, cheek stripes, tears and mouth. The projecting nose is geometry."""
    crying = kind == "feedback"
    worried = kind == "static"
    pic = Image.new("RGBA", (32, 40))
    pen = ImageDraw.Draw(pic)
    for y in range(40):
        for x in range(32):
            # Violet underpainting with pink stage light and blue shadows.
            k = abs(x - 15.5) / 16
            pic.putpixel((x, y), (int(189 - 75 * k - 1.2 * y), int(93 - 38 * k), int(221 - 33 * k), 255))

    def draw(points, color, width=1, alpha=255):
        pen.line(points, (*rgb(color), alpha), width)

    def draw_side(flip):
        def path(points, color, width=1, alpha=255):
            draw([(31 - x if flip else x, y) for x, y in points], color, width, alpha)

        def eye(bounds, color, alpha=255):
            x, y, r, b = bounds
            pen.ellipse((31 - r, y, 31 - x, b) if flip else bounds, (*rgb(color), alpha))

        # High inner brows and deep sockets give the fans their anxious look.
        path([(1, 13), (5, 8), (10, 7), (13, 4)], "693181", 3)
        path([(2, 12), (5, 9), (10, 8), (13, 5)], "39205e", 2)
        path([(4, 8), (9, 6), (12, 3)], "dc87f6")
        eye((1, 10, 14, 23), "492063")
        eye((2, 10, 14, 21), "ff8cbb" if not worried else "ffc7ec", 95)
        eye((3, 11, 13, 20), "ffdfed", 70)
        top = 11 if worried else 12
        eye((5, top, 13, 20), "180e36")
        eye((6, top + 2, 12, 20), "422264")
        eye((6, top + 1, 12, 18), "1e113f")
        eye((7, top + 1, 10, top + 4), WHITE, 5)
        eye((11, top + 5, 12, top + 6), "ffd7ff", 12)
        path([(3, 21), (7, 23), (12, 22)], "a044ad", 2)
        path([(0, 24), (5, 26), (7, 25)], "5965de", 2)
        path([(1, 28), (4, 29)], "8b98fc", 2)
        if crying:
            path([(3, 20), (6, 21), (12, 20)], "8deaff", 2, 24)
            path([(5, 21), (4, 24), (5, 28), (4, 31), (4, 35)], "44bcff", 3, 52)
            path([(6, 21), (5, 25), (6, 28), (4, 31)], "f0ffff", 1, 5)
            eye((3, 33, 5, 36), "91f5ff", 12)
        elif not worried:
            path([(3, 20), (7, 21), (11, 21)], "ae92ff", 1, 45)

    draw_side(False)
    draw_side(True)
    if worried:
        draw([(10, 33), (14, 30), (17, 30), (21, 33)], INK, 2)
        draw([(12, 34), (18, 34)], "dd8ad6")
    else:
        end = 38 if crying else 36
        pen.rounded_rectangle((8, 27, 23, end), radius=4, fill="#200c39", outline="#64206e")
        pen.ellipse((11, end - 4, 20, end - 1), fill="#e951a3")
        for x in [10, 20]:
            pen.polygon([(x, end - 1), (x + 1, end - 4), (x + 2, end - 1)], fill="#ffdef9")
        draw([(11, end), (20, end)], "fb8ad7")
    return pic


def tee(kind):
    base = {"feedback": "#ffd29e", "static": "#ffeeae", "bass_drop": "#ffc39f"}[kind]
    pic = Image.new("RGBA", (24, 28), base)
    p = ImageDraw.Draw(pic)
    p.polygon(
        [
            (0, 9),
            (8, 11),
            (6, 4),
            (12, 12),
            (23, 5),
            (18, 16),
            (23, 20),
            (15, 19),
            (12, 26),
            (9, 19),
            (0, 23),
            (4, 15),
        ],
        fill="#f2ad71",
    )
    p.line([(4, 0), (8, 4), (15, 4), (19, 0)], fill="#6855be", width=3)
    # A pixel heart with a blue sound wave across it.
    p.polygon([(4, 10), (8, 7), (12, 10), (16, 7), (20, 10), (20, 14), (12, 22), (4, 14)], fill="#e73786")
    p.line([(1, 15), (7, 15), (10, 11), (13, 18), (16, 13), (19, 15), (23, 15)], fill="#4836a7", width=2)
    p.line([(0, 26), (23, 26)], fill="#d98e73", width=2)
    return pic


def lightstick():
    pic = Image.new("RGBA", (16, 16), "#710e60")
    p = ImageDraw.Draw(pic)
    for row, pattern in enumerate(["01100110", "11111111", "11111111", "01111110", "00111100", "00011000"]):
        for col, bit in enumerate(pattern):
            if bit == "1":
                pic.putpixel((4 + col, 5 + row), (255, 240, 255, 4))
    for x, y in [(3, 6), (5, 3), (10, 3), (12, 6), (7, 13), (8, 13)]:
        p.point((x, y), fill=(255, 79, 192, 12))
    return pic


class Fan:
    # Build in half-texel steps, then convert to Bedrock's 16 units per block.
    def __init__(self, kind):
        self.kind = kind
        self.bones = []
        self.atlas = Image.new("RGBA", (256, 256))
        self.tiles = {}
        self.rng = Random(124)
        for name, x, pic in [("face", 0, face(kind)), ("tee", 32, tee(kind)), ("heart", 56, lightstick())]:
            self.atlas.paste(pic, (x, 0))
            self.tiles[name] = {"uv": [x, 0], "uv_size": list(pic.size)}

    def tile(self, color, lit=False):
        if color in self.tiles:
            return self.tiles[color]
        key = (color, lit)
        if key not in self.tiles:
            slot = len(self.tiles)
            u, v = 16 * (slot % 16), 48 + 16 * (slot // 16)
            for x in range(16):
                for y in range(16):
                    light = (1.12 if y == 0 else 0.83 if y == 15 else 1) * self.rng.uniform(0.96, 1.04)
                    self.atlas.putpixel((u + x, v + y), (*rgb(color, light), 12 if lit else 255))
            self.tiles[key] = {"uv": [u, v], "uv_size": [16, 16]}
        return self.tiles[key]

    def bone(self, name, pivot, parent="body"):
        part = {"name": name, "pivot": [n / 2 for n in pivot], "cubes": []}
        if parent:
            part["parent"] = parent
        self.bones.append(part)

    def box(self, x, y, z, w, h, d, color, front=None, lit=False):
        base = self.tile(color, lit)
        uv = {side: base for side in ("north", "south", "up", "down", "east", "west")}
        if front:
            uv["north"] = self.tile(front)
        cube = {"origin": [(x - w / 2) / 2, y / 2, (z - d / 2) / 2], "size": [w / 2, h / 2, d / 2], "uv": uv}
        self.bones[-1]["cubes"].append(cube)

    def head(self, skin):
        b = self.box
        self.bone("head", [0, 24, -3])
        b(0, 22, -4, 12, 15, 12, skin, "face")
        b(0, 20.5, -6, 8, 2, 7, skin)
        b(0, 20, -7, 5, 1, 5, skin)
        # Bridge and tip of the long angular nose.
        b(0, 27, -10.45, 1, 6, 1, "b766df")
        b(0, 26.5, -11, 1.6, 3, 1.5, "ce76e4")
        b(0, 26, -11.5, 2, 1, 1.5, "9059cf")
        b(-0.4, 27, -11.82, 0.45, 2, 0.25, "ffabef")
        b(0, 34, -3, 14, 4, 13, HAIR)
        b(0, 37, -3, 10, 2, 11, LOCK)
        b(0, 22, 2.5, 14, 14, 4, HAIR)
        for s in (-1, 1):
            # Stepped centre part above the face, and ears behind the side locks.
            for i in range(3):
                b(s * (1.5 + 2 * i), 36 - i, -9.8, 2, 2 + i, 1.5, LOCK if i == 0 else HAIR)
            b(s * 6.4, 22, -5, 2.5, 14, 11, HAIR)
            b(s * 7.5, 28, -4, 2, 4, 3, skin)
            b(s * 8.5, 31, -4, 1, 2, 2, "a75fca")
            b(s * 6.4, 21, -10, 2, 14, 1.5, LOCK)
            b(s * 6.9, 26, -10.8, 0.5, 8, 0.5, EDGE)
            b(s * 4.5, 37, -7, 1, 1.5, 4, EDGE)
        # Keep the long hair independent of head tracking so it stays on the shirt.
        self.bone("hair", [0, 23, -2])
        b(0, 9, 4, 13, 15, 3, HAIR)
        for s in (-1, 1):
            b(5 * s, 7, 5, 2, 16, 2, LOCK)
            b(6 * s, 9, -9.5, 2, 14, 2, HAIR)
            b(5.5 * s, 7, -9.8, 1, 9, 1, LOCK)
            b(4 * s, 12, -8, 1, 10, 1, LOCK)
            b(3 * s, 8, 5, 1, 14, 1, EDGE)

    def wand(self, s, side):
        # Finger-width handle, stepped pentagonal rim and a luminous heart.
        x = 12 * s
        self.bone(side + "_lightstick", [x, 14, -13], side + "_arm")
        b = self.box
        b(x, 8, -13, 1.5, 12, 1.5, "421949")
        b(x, 17, -13, 2.5, 1, 2, PINK, lit=True)
        b(x, 19, -13, 7, 5, 2, PINK, lit=True)
        b(x, 18, -13, 5, 1, 2, PINK, lit=True)
        b(x, 24, -13, 5, 1, 2, PINK, lit=True)
        b(x, 25, -13, 3, 1, 2, PINK, lit=True)
        b(x, 26, -13, 1, 0.5, 2, PINK, lit=True)
        for edge in (-1, 1):
            b(x + edge * 3, 20, -14.1, 0.45, 3.5, 0.3, "ffcaf9", lit=True)
            b(x + edge * 2, 24, -14.1, 1, 1, 0.3, "ffcaf9", lit=True)
        b(x, 25, -14.1, 3, 0.7, 0.3, "ffcaf9", lit=True)
        b(x, 18.5, -14.1, 4, 0.45, 0.3, "ff9dde", lit=True)
        b(x, 19, -14.1, 5, 5, 0.5, "94205d", "heart")
        b(x, 20, -11.9, 5, 3, 0.5, "ffb8e2", lit=True)

    def build(self):
        b = self.box
        skin = {"feedback": "b350bf", "static": "6652cd", "bass_drop": "8046be"}[self.kind]
        self.bone("body", [0, 10, 0], None)
        b(0, 8, 0, 13, 16, 8, "ffdc9f", "tee")
        b(0, 20, -1, 16, 5, 9, "eec38b")
        b(0, 22, -2, 7, 4, 6, skin)
        for s, side in [(-1, "right"), (1, "left")]:
            self.bone(side + "_leg", [3 * s, 9, 0], None)
            b(s * 3, 1, 0, 5, 9, 6, "302564")
            b(s * 3, 0, -1, 5, 3, 8, INK)
            b(s * 3, 0, -1, 5.2, 1, 8.2, "8463ce")
            self.bone(side + "_arm", [s * 8, 22, 0])
            b(s * 9, 17, 0, 6, 7, 8, "ffdda1")
            b(s * 9, 18, 0, 6.2, 1.5, 8.2, "7372e1")
            b(s * 9, 11, 0, 3, 6, 4, skin)
            b(s * 9, 10, -4, 3, 4, 8, skin)
            has_wand = self.kind == "feedback" or (self.kind == "static" and s == 1)
            if has_wand:
                b(s * 10, 11, -9, 4, 5, 4, skin)
                b(s * 11, 12, -12, 4, 5, 3, "914ec9")
                for i in range(3):
                    b(s * 11, 12 + i * 1.7, -14, 4, 1.2, 1.5, "c16ae5")
                    b(s * 9, 12 + i * 1.7, -14, 1, 1, 2, INK)
                self.wand(s, side)
            else:
                # Long fingers raised towards the cheeks, or an empty reaching hand.
                high = self.kind == "bass_drop"
                b(s * 9, 11, -9, 3, 9 if high else 4, 4, skin)
                y = 18 if high else 12
                b(s * 8, y, -11.5, 5, 4, 3, "9e56cb")
                for i, h in enumerate((4, 4.5, 4, 3)):
                    x = s * (5.75 + i * 1.5)
                    b(x, y + 2, -13, 1.3, h, 2, "cb75e4")
                    b(x - 0.35 * s, y + 2 + h, -13.3, 1, 1.15, 1, INK)
                    b(x - 0.8 * s, y + 3 + h, -13.5, 0.55, 0.7, 1, INK)
                b(s * 5.4, y + 1, -12.6, 2, 1.25, 1.6, "b464df")
        self.head(skin)

    def save(self, rp):
        desc = {
            "identifier": "geometry.kitpop." + self.kind,
            "texture_width": 256,
            "texture_height": 256,
            "visible_bounds_width": 3,
            "visible_bounds_height": 3,
            "visible_bounds_offset": [0, 1, 0],
        }
        payload = {
            "format_version": "1.12.0",
            "minecraft:geometry": [{"description": desc, "bones": self.bones}],
        }
        path = rp / f"models/entity/kitpop/{self.kind}.geo.json"
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_text(
            json.dumps(payload, separators=(",", ":")).replace('{"origin":', '\n{"origin":') + "\n"
        )
        self.atlas.save(rp / f"textures/entity/kitpop/{self.kind}.png")


def render(fan, yaw):
    """Draw visible texels from the exported cuboids in their resting pose."""
    scale = 20
    image = Image.new("RGBA", (40 * scale, 42 * scale))
    pen = ImageDraw.Draw(image)
    s, c = sin(radians(yaw)), cos(radians(yaw))

    def project(x, y, z):
        return (round((20 + c * x - s * z) * scale), round((40 - y - 0.09 * (s * x + c * z)) * scale))

    surfaces = []
    for part in fan.bones:
        for cube in part["cubes"]:
            x, y, z = [n * 2 for n in cube["origin"]]
            w, h, d = [n * 2 for n in cube["size"]]
            # origin, across, down
            planes = [
                ("north", (x, y + h, z), (w, 0, 0), (0, -h, 0), 1),
                ("up", (x, y + h, z + d), (w, 0, 0), (0, 0, -d), 1.1),
            ]
            if s < 0:
                planes.append(("east", (x + w, y + h, z), (0, 0, d), (0, -h, 0), 0.77))
            if s > 0:
                planes.append(("west", (x, y + h, z + d), (0, 0, -d), (0, -h, 0), 0.77))
            for face, start, right, down, shade in planes:
                uv = cube["uv"][face]
                u, v = uv["uv"]
                a, b = uv["uv_size"]
                for j in range(b):
                    for i in range(a):
                        points = []
                        for dx, dy in [(0, 0), (1, 0), (1, 1), (0, 1)]:
                            points.append(
                                tuple(
                                    o + (i + dx) * r / a + (j + dy) * t / b
                                    for o, r, t in zip(start, right, down)
                                )
                            )
                        depth = sum(s * q[0] + c * q[2] - 0.09 * q[1] for q in points) / 4
                        r, g, blue, alpha = fan.atlas.getpixel((u + i, v + j))
                        color = tuple(
                            min(255, round(ch * (shade if alpha > 128 else 1))) for ch in (r, g, blue)
                        )
                        surfaces.append((depth, [project(*q) for q in points], color))
    for _, points, color in sorted(surfaces, key=lambda row: row[0], reverse=True):
        pen.polygon(points, fill=color)
    return image


def build_demons(root):
    canvas = Image.new("RGB", (1200, 486))
    pen = ImageDraw.Draw(canvas)
    font = ImageFont.load_default(size=23)
    for y in range(486):
        t = sin(y / 486 * 3.14)
        pen.line((0, y, 1199, y), (int(22 + 32 * t), int(14 + 15 * t), int(53 + 71 * t)))
    thumbs = []
    for i, (kind, label, yaw) in enumerate(
        zip(KINDS, ["Feedback", "Static", "Bass Drop"], [-9, 0, 10], strict=True)
    ):
        fan = Fan(kind)
        fan.build()
        fan.save(root / "kit_pop_rp")
        view = render(fan, yaw)
        x = 400 * i
        pen.ellipse((x + 93, 382, x + 307, 418), fill="#130f32")
        small = view.resize((400, 420), Image.Resampling.LANCZOS)
        canvas.paste(small, (x, 0), small)
        pen.text((x + 200, 449), label, font=font, anchor="mm", fill="#fff6ff")
        thumbs.append(view.resize((24, 25), Image.Resampling.BOX))
    canvas.save(root / "artifacts/kit-pop-demons.png")
    return thumbs
