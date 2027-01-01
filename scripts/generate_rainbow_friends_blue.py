# /// script
# dependencies = ["pillow"]
# ///
"""Rebuild Blue with uv run scripts/generate_rainbow_friends_blue.py."""
from functools import partial

from rainbow_friends_model import Model, box as cuboid

COLORS = {
    "blue": "365ae8", "light": "486df6", "shade": "2948c7", "sole": "253faa",
    "eye": "fffdf6", "rim": "131534", "ink": "0b0c1c", "glint": "ffffff",
    "gold": "ffcc03", "amber": "ef9200", "lemon": "ffec63", "thread": "202035",
    "tongue": "f49aca", "pink": "ffbedb", "drool": "42e9ef", "foam": "a5fff8",
}
box = partial(cuboid, COLORS)


def head():
    parts = [
        box("shade", 0, 28, 0, 10, 1, 10),
        box("blue", 0, 29, 0, 13, 1, 12),
        box("blue", 0, 30, 0, 15, 10, 13),
        box("blue", 0, 29.96, -6.75, 12.2, 10.04, 0.5),
        box("blue", 0, 40, 0, 13, 1.5, 11),
        box("light", 0, 41.5, 0, 10, 1, 9),
    ]
    for sign in (-1, 1):
        parts.append(box("blue", sign*8, 32, 0, 1, 6, 10))

    # A shallow arc across the top and a deeper curve along the bottom of the grin.
    for y, h, w in ((30, 0.7, 6), (30.7, 0.8, 9), (31.5, 0.9, 11), (32.4, 1, 12)):
        parts.append(box("ink", 0, y, -7.1, w, h, 0.4))
    for sign in (-1, 1):
        parts.append(box("ink", sign*4.8, 33.4, -7.1, 2.4, 0.5, 0.4))
        parts.append(box("ink", sign*5.55, 33.9, -7.1, 0.9, 0.5, 0.4))
        parts.append(box("pink", sign*1.35, 31, -7.4, 2.2, 0.45, 0.35))
    parts.append(box("tongue", 0, 30.35, -7.4, 5.5, 0.7, 0.4))
    parts.extend([
        box("drool", -3.2, 29.65, -7.6, 3.5, 0.7, 0.7),
        box("drool", -4.65, 30.35, -7.6, 1.8, 0.75, 0.7),
        box("drool", -5.45, 31.1, -7.6, 1.2, 0.85, 0.7),
    ])
    return parts


def eye(x, button):
    parts = []
    for color, width, z, depth in (("rim", 5.7, -7, 1.2), ("eye", 5.05, -7.6, 0.75)):
        for y, h, w in ((-0.5*width, 0.8, width-1.8), (-0.5*width+0.8, width-1.6, width),
                        (0.5*width-0.8, 0.8, width-1.8)):
            parts.append(box(color, x, round(37.2+y, 3), z, round(w, 3), round(h, 3), depth))
    if button:
        # Four button holes connected by crossed stitches.
        for sign in (-1, 1):
            for level in (-1, 1):
                parts.append(box("ink", x+sign*1.29, 36.7+level*1.29, -8.05, 1, 1, 0.3))
                parts.append(box("thread", x+sign*0.7, 36.82+level*0.7, -8.18, 0.8, 0.8, 0.25))
        parts.append(box("thread", x, 36.75, -8.2, 0.95, 0.95, 0.3))
    else:
        for y, h, w in ((35.5, 0.6, 2.1), (36.1, 2.6, 3.3), (38.7, 0.6, 2.1)):
            parts.append(box("ink", x+0.25, y, -8.1, w, h, 0.45))
        parts.append(box("glint", x+0.85, 37.9, -8.35, 0.65, 0.65, 0.15))
    return parts


def crown():
    parts = [
        box("amber", 2, 41, 0, 10.5, 1.6, 8.5),
        box("gold", 2, 42.6, 0, 10.5, 1.25, 8.5),
        box("lemon", 2, 42.75, -4.3, 9.9, 0.35, 0.2),
    ]
    for sign in (-1, 1):
        # Raised points all around a hollow top.
        for x in (-1.9, 5.9):
            parts.append(box("gold", x, 43.85, sign*3.25, 2.7, 1.25, 2))
            parts.append(box("gold", x, 45.1, sign*3.25, 1.55, 1.55, 2))
        parts.append(box("gold", 2, 43.85, sign*3.25, 3.4, 1.5, 2))
        parts.append(box("gold", 2, 45.35, sign*3.25, 2.2, 1.6, 2))
        parts.append(box("gold", 2, 46.95, sign*3.25, 1.15, 1, 2))
        parts.append(box("gold", 2+sign*4.25, 43.85, 0, 2, 2, 2.6))
    return parts


def model():
    blue = Model()
    bone = blue.bone
    bone("hips", None, [0, 12, 0], [box("blue", 0, 11, 0, 13.8, 4, 8.8)])
    bone("body", "hips", [0, 13, 0], [
        box("blue", 0, 12, 0, 14, 8, 10),
        box("blue", 0, 20, 0, 13.5, 6.5, 9.5),
        box("blue", 0, 26.5, 0, 12, 2, 9),
        box("shade", 0, 27, 0, 8, 3, 7.5),
    ])
    bone("head", "body", [0, 31, 0], head())
    bone("crown", "head", [2, 42, 0], crown())
    bone("eye", "head", [3.7, 37.2, -7], eye(3.7, False))
    bone("button", "head", [-3.7, 37.2, -7], eye(-3.7, True))
    bone("drip", "head", [-3.85, 30, -7.6], [
        box("drool", -3.85, 26.5, -7.65, 1.1, 3.6, 0.9),
        box("drool", -3.85, 25.55, -7.7, 1.9, 1.65, 1.35),
        box("drool", -3.85, 25.15, -7.7, 1.1, 0.4, 1),
        box("foam", -3.45, 26.25, -8.4, 0.45, 0.65, 0.15),
    ])
    for side, s in (("left", 1), ("right", -1)):
        x = s*4.25
        bone(side+"_leg", "hips", [x, 12.5, 0], [
            box("blue", x, 2, 0, 5.9, 11.7, 7.1),
            box("blue", x, 0.6, -0.75, 6.1, 3, 8.8),
            box("sole", x, 0, -0.7, 5.6, 0.6, 8),
        ])
        x = s*7.95
        bone(side+"_arm", "body", [x, 25, 0], [
            box("blue", x, 16, 0, 5.7, 10.9, 6),
            box("blue", x, 26.9, 0, 4.5, 1, 4.8),
        ])
        bone(side+"_forearm", side+"_arm", [x, 17.5, 0], [
            box("blue", x, 9.5, 0, 5.3, 9.5, 5.7),
            box("blue", x, 8.2, 0, 4.45, 1.3, 4.85),
            box("blue", x, 7.65, 0, 3.15, 0.55, 3.6),
        ])
    return blue


if __name__ == "__main__":
    model().save("blue", COLORS, width=5, height=5, center=1.5)
