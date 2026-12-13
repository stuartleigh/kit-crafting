"""Rebuild the plush model and pixel atlas for Mommy Long Legs with Pillow."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
COLORS = {
    "pink": "#f692b9", "dress": "#e22b82", "hair": "#ce1973", "curl": "#f34599",
    "cuff": "#82dcec", "sole": "#b51a61", "blush": "#f785b1", "glove": "#dc267a",
}


def texture(name, colors, draw_face):
    atlas = Image.new("RGB", (256, 256))
    rng = Random(1222)
    for index, material in enumerate(COLORS):
        base = ImageColor.getrgb(colors[material])
        tile = Image.new("RGB", (64, 64))
        for y in range(64):
            for x in range(64):
                shade = rng.randint(-5, 5)
                if (x + y // 2) % 7 == 0 and y % 5 < 3:
                    shade += 9
                tile.putpixel((x, y), tuple(min(255, c + shade) for c in base))
        atlas.paste(tile, (64 * (index % 4), 64 * (index // 4)))

    face = atlas.crop((0, 0, 64, 52))
    draw_face(ImageDraw.Draw(face))
    atlas.paste(face, (0, 144))
    atlas.save(RP / f"textures/entity/{name}.png")


def smile(draw):
    ink = "#28192e"
    for x in (17, 46):
        for offset in (-6, 0, 6):
            draw.line((x + offset, 14, x + offset * 1.7, 6), fill=ink, width=2)
        draw.ellipse((x-9, 11, x+9, 30), fill="#fff9ef", outline=ink, width=2)
        draw.ellipse((x-7, 14, x+7, 28), fill="#a6de6a", outline="#659642")
        draw.ellipse((x-3, 17, x+3, 25), fill=ink)
        draw.rectangle((x-2, 17, x, 19), fill="#fffbee")
        draw.ellipse((x-6, 32, x+5, 35), fill="#ec72a2")
    draw.polygon([(20, 36), (27, 38), (31, 36), (36, 38), (44, 36),
                  (34, 44), (29, 44)], fill="#be255e")
    draw.line([(18, 35), (26, 39), (32, 40), (39, 38), (45, 35)], fill=ink, width=2)


def angry_grin(draw):
    ink = "#1c0c23"
    for x, sign in ((16, 1), (47, -1)):
        for offset in (-7, 0, 7):
            draw.line((x+offset, 14, x+offset*1.6, 5), fill=ink, width=2)
        draw.ellipse((x-11, 9, x+11, 29), fill=ink)
        draw.ellipse((x-5, 14, x+5, 24), fill="#bbfb5e")
        draw.ellipse((x-3, 15, x+3, 23), fill=ink)
        draw.rectangle((x-2, 16, x, 18), fill="#ffffff")
        draw.line((x-11*sign, 7, x+12*sign, 15), fill=ink, width=4)
    draw.polygon([(1,23), (13,30), (31,34), (50,30), (62,23),
                  (56,36), (46,46), (32,50), (17,46), (7,36)], fill="#a51453")
    draw.polygon([(4,26), (15,32), (31,35), (49,32), (59,26),
                  (52,37), (43,44), (31,47), (20,44), (11,37)], fill=ink)
    for x, y in [(10,30), (17,33), (24,34), (31,35), (38,34), (45,33), (52,30)]:
        draw.polygon([(x-2,y), (x+2,y), (x,y+5)], fill="#fff1de")


def box(x, y, z, w, h, d, color):
    """Centre each piece on x and z, measuring y from its bottom."""
    slot = list(COLORS).index(color)
    origin = [round(x - w/2, 3), y, round(z - d/2, 3)]
    return {"origin": origin, "size": [w, h, d], "uv": [slot % 4 * 64, slot // 4 * 64]}


def bone(name, parent, pivot, *cubes):
    result = {"name": name, "pivot": pivot, "cubes": list(cubes)}
    if parent:
        result["parent"] = parent
    return result


def head():
    face = box(0, 44, -0.5, 11, 9, 8, "pink")
    face["uv"] = {side: {"uv": [0, 0], "uv_size": [11, 9]}
                  for side in ("south", "west", "east", "up", "down")}
    face["uv"]["north"] = {"uv": [0, 144], "uv_size": [64, 52]}
    return [
        bone("head", "spine", [0, 43, 0], face,
             box(0, 43, -0.2, 8, 1, 6.6, "pink"),
             box(0, 46, 3, 11.6, 7, 3, "hair"),
             box(0, 53, 0, 12, 2, 8, "hair"),
             box(0, 54.8, 0, 8, 1, 6, "curl"),
             box(0, 52.3, -4.4, 10.5, 2.1, 1.4, "curl"),
             box(-4.8, 51.2, -4, 1.5, 1.8, 1.6, "hair"),
             box(2, 51.5, -4.7, 5, 1.1, 1.1, "hair"),
             # Stepped forelock curling back on itself.
             box(5, 52.4, -4, 3.9, 3.8, 3.2, "dress"),
             box(5, 53.1, -5.8, 2.8, 2.6, 0.6, "hair"),
             box(5.5, 53.8, -6.2, 1.7, 1.2, 0.6, "curl"),
             box(-6.6, 52.2, 0.4, 2, 3.6, 5.2, "cuff")),
        bone("ponytail", "head", [-6.5, 54, 1],
             box(-8.1, 52, 1, 3, 4.5, 3.4, "hair"),
             box(-9.3, 49, 1.3, 3.2, 5.4, 3.1, "dress"),
             box(-9.9, 51, -0.3, 1, 3, 0.6, "curl"),
             box(-8.6, 45.6, 2, 3, 4, 3.3, "hair")),
        bone("ponytail_tip", "ponytail", [-8.6, 46, 2],
             box(-7.9, 42, 2.5, 2.9, 4.7, 3, "dress"),
             box(-9.2, 40, 2.6, 3, 3.2, 2.8, "hair"),
             box(-10.9, 39.5, 2.6, 2.1, 2.5, 2.2, "curl")),
    ]


def limbs(side, sign, extension):
    shoulder = [sign * 3.6, 39, 0]
    hip = [sign * 2.2, 30, 0]
    x = shoulder[0]
    elbow = 27 - extension
    arm = side + "_arm"
    leg = side + "_leg"
    # Separate swivel and bend pivots let her plant each hand and foot on the crawl.
    return [
        bone(arm + "_swivel", "shoulders", shoulder),
        bone(arm, arm + "_swivel", shoulder, box(x, 26.6-extension, 0, 1.9, 13.2+extension, 1.9, "pink")),
        bone(side + "_forearm", arm, [x, elbow, 0],
             box(x, 17-extension, 0, 1.8, 10.7, 1.8, "pink"),
             box(x, 16.1-extension, 0, 2.6, 1.6, 2.6, "cuff"),
             box(x, 13.8-extension, 0, 2.9, 2.4, 2.6, "glove"),
             box(x, 13-extension, -0.35, 2.3, 1, 2, "glove"),
             box(x-sign*1.5, 14.3-extension, -0.6, 1.1, 1.5, 1.7, "dress")),
        bone(leg + "_swivel", "hips", hip),
        bone(leg, leg + "_swivel", hip, box(hip[0], 15.5, 0, 2.1, 15, 2.1, "pink")),
        bone(side + "_shin", leg, [hip[0], 16, 0],
             box(hip[0], 4, 0, 2, 12.5, 2, "pink"),
             box(hip[0], 2.7, 0, 2.9, 2, 2.9, "cuff")),
        bone(side + "_shoe", side + "_shin", [hip[0], 2.8, 0],
             box(hip[0], 0.45, -0.8, 4, 2.35, 5.3, "dress"),
             box(hip[0], 0.45, -3.8, 3.4, 1.7, 1, "dress"),
             box(hip[0], 0, -1.2, 3.9, 0.45, 6, "sole")),
    ]


def model(name, extension):
    bones = [
        bone("hips", None, [0, 30, 0],
             box(0, 28, 0, 8, 6, 7, "dress"), box(0, 27.2, 0, 6, 0.8, 5, "dress"),
             box(0, 34, 0, 6, 1, 5, "dress")),
        bone("spine", "hips", [0, 30, 0],
             box(0, 32, 0, 3, 5, 3, "hair"), box(0, 36, 0, 5.6, 4, 4.6, "dress"),
             box(0, 39.5, 0, 5, 1.2, 4, "pink"), box(0, 40, 0, 2.8, 3.6, 2.8, "pink"),
             box(0, 41.4, 0, 3.5, 1.1, 3.5, "cuff")),
        bone("shoulders", "spine", [0, 39, 0]),
        *head(), *limbs("left", 1, extension), *limbs("right", -1, extension),
    ]
    desc = {"identifier": f"geometry.poppy_playtime_kit.{name}",
            "texture_width": 256, "texture_height": 256,
            "visible_bounds_width": 6, "visible_bounds_height": 5,
            "visible_bounds_offset": [0, 1.75, 0]}
    geometry = {"format_version": "1.12.0", "minecraft:geometry": [{"description": desc, "bones": bones}]}
    (RP / f"models/entity/{name}.geo.json").write_text(json.dumps(geometry, indent=2) + "\n")


if __name__ == "__main__":
    texture("mommy_long_legs", COLORS, smile)
    model("mommy_long_legs", extension=0)
    angry_colors = {**COLORS, "pink": "#f17da3", "dress": "#bc135e", "hair": "#931048",
                    "curl": "#ed286a", "glove": "#a90a50", "sole": "#631033"}
    texture("angry_mommy_long_legs", angry_colors, angry_grin)
    model("angry_mommy_long_legs", extension=9)
