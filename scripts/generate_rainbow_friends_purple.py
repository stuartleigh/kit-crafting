# /// script
# dependencies = ["pillow"]
# ///
"""Rebuild Purple with uv run scripts/generate_rainbow_friends_purple.py."""
from functools import partial

from rainbow_friends_model import Model, box as cuboid

COLORS = {
    "purple": "9903cb", "light": "ad19df", "shade": "7a06ac", "dark": "550781",
    "eye": "fffcff", "rim": "250e35", "ink": "10091b", "glint": "ffffff",
    "collar": "faf4ff", "fold": "c6b7df", "violet": "8a0aba", "tips": "a913d8",
    "metal": "5c677e", "steel": "9eacc3", "iron": "333949", "warning": "ffbb30",
}
box = partial(cuboid, COLORS)


def head():
    pieces = []
    for y, h, w, d, color in (
        (18, 1, 8, 7, "shade"), (19, 1, 11, 10, "purple"),
        (20, 2, 13, 12, "purple"), (22, 6, 14, 13, "purple"),
        (28, 2, 13, 12, "purple"), (30, 1, 11, 10, "purple"),
        (31, 1, 8, 7, "light"),
    ):
        pieces.append(box(color, 0, y, -2.5, w, h, d-2))
        for s in (-1, 1):
            pieces.append(box(color, 0, y, -2.5+s*(d/2-0.5), w-3, h, 1))
    return pieces


def eye(s):
    parts = []
    for color, z, depth, width, height in (
        ("rim", -8.55, 2.3, 6.6, 7.3), ("eye", -9.4, 1.8, 5.95, 6.65),
        ("ink", -10.4, 0.55, 4.15, 4.9),
    ):
        x = 3.5*s
        for dy, h, w in ((0, 0.65, width-2.5), (0.65, 0.7, width-1),
                         (1.35, height-2.7, width), (height-1.35, 0.7, width-1),
                         (height-0.65, 0.65, width-2.5)):
            parts.append(box(color, x, round(24.25-height/2+dy, 3), z,
                             round(w, 3), round(h, 3), depth))
    parts.append(box("glint", 3.5*s+0.85, 25.1, -10.7, 0.65, 0.65, 0.15))
    return parts


def collar():
    parts = [
        box("fold", 0, 17, -1.6, 10, 1.8, 6.4),
        box("collar", 0, 17.5, -1.7, 11.4, 1.25, 6.9),
    ]
    for n in range(-2, 3):
        y = 17.45 + abs(n)*0.5
        for i, w in enumerate((2.4, 1.65, 0.8)):
            parts.append(box("collar", n*2.55, round(y-i, 2), -5.45, w, 1, 1.5))
    return parts


def hand(x, sign):
    palm = [box("purple", x, -11.9, -2.5, 5.1, 2.15, 4.6),
            box("purple", x-sign*2.9, -11.8, -3.25, 1.6, 1.65, 2.6),
            box("tips", x-sign*3.85, -11.9, -4.4, 1.35, 1.4, 1.7)]
    fingers = []
    for n, length in ((-1, 3.8), (0, 5), (1, 4.4)):
        fingers.append(box("purple", x+n*1.85, -12, -4.4-length/2, 1.5, 1.6, length))
        fingers.append(box("tips", x+n*2.55, -12, -4.85-length, 1.4, 1.35, 1.5))
    return palm, fingers


def vent(bone):
    # The grate rides with the entity. No blocks are placed in the world.
    frame = [box("ink", 0, 0, z, 23, 0.5, depth)
             for z, depth in ((-7.5, 7), (0, 8), (7.5, 7))]
    for s in (-1, 1):
        frame.extend([
            box("iron", 0, 0, s*12, 28, 1.5, 2),
            box("metal", 0, 1.5, s*12, 28, 0.5, 2),
            box("metal", s*12.75, 0, 0, 2.5, 2, 22),
            box("steel", s*11.65, 2, 0, 0.45, 0.25, 21),
        ])
        for x in (-12.5, 12.5):
            frame.append(box("steel", x, 2, s*12, 1, 0.35, 1))
        for x in (-8, -4, 0, 4, 8):
            frame.append(box("warning", x, 2, s*12, 2, 0.1, 1.8))
    bone("vent", None, [0, 0, 0], frame)
    for side, s in (("left", 1), ("right", -1)):
        bars = [box("metal", s*5.85, 0.8, z, 11.5, 0.9, 1.6)
                for z in (-10, -7, -4, 4, 7, 10)]
        bars.append(box("iron", s*10.6, 0.65, 0, 1.2, 0.8, 21.8))
        bone(side+"_grate", "vent", [s*11.5, 1, 0], bars)
    # Just the eyes show through the gap between the slats.
    eyes = []
    for s in (-1, 1):
        eyes.extend([box("purple", s*3, 0.55, 0, 5.2, 0.7, 5),
                     box("eye", s*3, 1.25, 0, 4.4, 0.65, 4.6),
                     box("ink", s*3, 1.9, 0, 2.5, 0.25, 3)])
    bone("peek", "vent", [0, 1.25, 0], eyes)


def model():
    purple = Model()
    bone = purple.bone
    vent(bone)
    bone("emerge", None, [0, 0, 0], [])
    bone("hips", "emerge", [0, 7, 2], [box("purple", 0, 5.5, 2, 4, 4, 4)])
    bone("body", "hips", [0, 7, 2], [
        box("purple", 0, 7, 1, 3.7, 6, 4),
        box("purple", 0, 11.5, -0.5, 3.8, 6.6, 3.9),
        box("purple", 0, 15, -1, 7, 3.3, 3.4),
    ])
    bone("collar", "body", [0, 17.5, -1.6], collar())
    bone("head", "body", [0, 20, -2.5], head())
    bone("eyes", "head", [0, 24.25, -9], eye(1)+eye(-1))
    for side, s in (("left", 1), ("right", -1)):
        # Wide, folded hind legs and three toes on each foot.
        x = 13*s
        bone(side+"_leg", "hips", [s*1.5, 7, 2], [
            box("violet", s*6.6, 6, 2, 11, 2.4, 2.6),
            box("purple", s*11.9, 6.5, 2, 4.2, 2.6, 3),
        ])
        bone(side+"_shin", side+"_leg", [x, 7.75, 2], [
            box("purple", x, 2.4, 2, 2.5, 5.6, 2.8),
            box("purple", s*12.15, 1, 1.7, 2.9, 2.65, 3),
            box("purple", s*11.6, 0.3, 0, 4, 1.9, 4),
        ] + [box("tips", s*(11.6+n*1.7), 0, -2.8, 1.3, 1.4, 4 if n==0 else 3)
             for n in (-1, 0, 1)])

        # Independent shoulders let the elbows swing out as the palms come forward.
        x = 3*s
        bone(side+"_shoulder", "body", [x, 16, -1], [])
        bone(side+"_arm", side+"_shoulder", [x, 16, -1], [
            box("purple", x, 3, -1, 2.9, 14.1, 3),
        ])
        bone(side+"_forearm", side+"_arm", [x, 4, -1], [
            box("purple", x, -10.9, -1, 2.6, 16, 2.75),
        ])
        palm, fingers = hand(x, s)
        bone(side+"_wrist", side+"_forearm", [x, -10, -1], [])
        bone(side+"_hand", side+"_wrist", [x, -10, -1], palm)
        bone(side+"_fingers", side+"_hand", [x, -11, -4.4], fingers)
    return purple


if __name__ == "__main__":
    model().save("purple", COLORS, width=7, height=5, center=1.1)
