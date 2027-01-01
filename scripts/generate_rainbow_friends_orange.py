# /// script
# dependencies = ["pillow"]
# ///
"""Rebuild Orange with uv run scripts/generate_rainbow_friends_orange.py."""
from functools import partial

from rainbow_friends_model import Model, box as cuboid

COLORS = {
    "orange": "ff7516", "light": "ff932a", "shade": "ea5411", "rust": "b3360a",
    "eye": "fffdf7", "rim": "442116", "ink": "0f0d18", "glint": "ffffff",
    "mouth": "331320", "tongue": "f54553", "tooth": "fff7e6", "throat": "a72933",
}
box = partial(cuboid, COLORS)


def teeth(upper):
    # Offset the lower teeth so they slot into the gaps as the jaw shuts.
    parts = []
    for s in (-1, 1):
        for i in range(7 if upper else 6):
            z = -21.4 + i*2 + (0 if upper else 1)
            for step, length in enumerate((1.55, 0.7)):
                y = 19.95-step*0.8 if upper else 18.7+step*0.8
                parts.append(box("tooth", s*(2.9 if upper else 2.15), y, z, 0.75, 0.8, length))
    for x in (-1.5, 0, 1.5):
        z = -22.35 if upper else -21.6
        parts.append(box("tooth", x, 20 if upper else 18.7, z, 1.2, 0.75, 0.8))
        parts.append(box("tooth", x, 19.3 if upper else 19.45, z, 0.6, 0.7, 0.8))
    return parts


def skull():
    parts = [
        box("orange", 0, 19.5, -6, 8.5, 4.8, 6.5),
        box("orange", 0, 20.75, -15.5, 7, 2.6, 14),
        box("light", 0, 23.35, -15.5, 6, 0.6, 13),
        box("orange", 0, 21, -22.75, 6.5, 2.75, 1.5),
        box("orange", 0, 23.75, -21.7, 5.8, 1.1, 3),
        box("mouth", 0, 20.3, -15.7, 5.1, 0.5, 12.4),
        box("throat", 0, 18.5, -8.9, 5.4, 2.6, 1.3),
    ]
    for s in (-1, 1):
        parts.append(box("rust", s*1.7, 24.7, -22.25, 1.1, 0.3, 1.25))
        parts.append(box("shade", s*4, 20.1, -6.6, 1.5, 3.8, 5.2))
        # A forked orange tuft peeks out behind each eye.
        parts.extend([
            box("orange", s*2.7, 24, -5.4, 1.35, 4.1, 1.6),
            box("orange", s*2.7, 27.65, -6.45, 1.3, 1.25, 3.2),
            box("orange", s*2.7, 28.4, -6.6, 1.2, 1.9, 1.25),
            box("orange", s*2.7, 29.9, -7.35, 1.15, 1.05, 1.55),
            box("orange", s*2.7, 28.8, -8.05, 1.15, 1, 1.1),
        ])
    return parts + teeth(True)


def eye(s):
    # Wrap each pupil around the front corner so it reads in profile too.
    return [
        box("rim", s*3.65, 22.3, -9.1, 4.4, 4.8, 4.4),
        box("eye", s*3.65, 22.65, -9.3, 4.65, 4.25, 4.4),
        box("eye", s*3.65, 26.9, -9.3, 3.6, 0.65, 3.25),
        box("ink", s*4.85, 23.45, -11.6, 2.1, 2.8, 0.5),
        box("ink", s*5.93, 23.65, -11.45, 0.55, 2.45, 0.75),
        box("ink", s*6, 23.55, -10.65, 0.5, 2.75, 1.65),
        box("glint", s*4.58, 25.25, -11.9, 0.5, 0.5, 0.15),
        box("glint", s*6.26, 25.2, -10.3, 0.12, 0.43, 0.43),
    ]


def model():
    orange = Model()
    bone = orange.bone
    bone("hips", None, [0, 10, 1], [
        box("orange", 0, 8, 1, 7.6, 5.8, 8),
        box("shade", 0, 7.3, 1, 6, 0.7, 6),
    ])
    bone("body", "hips", [0, 11, 1], [
        box("orange", 0, 11, -1.8, 7, 5, 7.5),
        box("orange", 0, 14, -4, 6.5, 4.5, 6.6),
        box("orange", 0, 17.2, -5.4, 6, 4, 5.8),
    ])
    bone("head", "body", [0, 20, -5.5], skull())
    bone("jaw", "head", [0, 19.7, -7.8], [
        box("orange", 0, 17, -14.55, 6, 1.5, 14.7),
        box("shade", 0, 17.25, -22.15, 5.5, 1.45, 1.1),
        box("mouth", 0, 18.5, -14.8, 5.5, 0.3, 14),
        box("tongue", 0, 18.8, -14.5, 3.3, 0.4, 11),
    ] + teeth(False))
    for side, s in (("left", 1), ("right", -1)):
        bone(side+"_eye", "head", [s*3.65, 24.85, -9.3], eye(s))
        x = s*4.1
        bone(side+"_arm", "body", [x, 16, -4], [
            box("orange", x, 12.4, -4, 2.4, 4.8, 2.7),
            box("orange", x, 11.6, -6.5, 2.2, 2.25, 5.6),
            box("orange", x, 11, -9.35, 3.1, 2.6, 1.9),
        ])
        claws = []
        for j in (-1, 0, 1):
            claws.append(box("orange", x+j*1.15, 11.25, -10.85, 0.9, 1.6, 2.9 if j==0 else 2))
            claws.append(box("shade", x+j*1.15, 10.5, -12.05 if j==0 else -11.6, 0.75, 1.5, 0.8))
        bone(side+"_hand", side+"_arm", [x, 12, -9.5], claws)
        bone(side+"_leg", "hips", [x, 10.5, 1], [
            box("orange", x, 7.5, 0.5, 4.3, 5, 5.2),
            box("orange", x, 5.5, -1.3, 3.85, 4.7, 4.4),
        ])
        bone(side+"_shin", side+"_leg", [x, 7, -1.8], [
            box("orange", x, 4.5, -0.15, 3, 2.9, 5.3),
            box("orange", x, 1.3, 1.2, 2.7, 4.3, 3),
        ])
        foot = [box("orange", x, 0.2, -0.3, 4.1, 2, 5.9)]
        for j in (-1, 0, 1):
            foot.append(box("orange", x+j*1.55, 0, -3.6, 1.35, 1.35, 4 if j==0 else 3))
        bone(side+"_foot", side+"_shin", [x, 1.6, 1.2], foot)
    parent = "hips"
    for i, (start, length, width) in enumerate(((4, 5, 4.9), (9, 5, 3.8), (14, 4, 2.9),
                                               (18, 4, 2), (22, 3, 1.2))):
        name = f"tail{i+1}"
        bone(name, parent, [0, 10, start], [
            box("orange", 0, 10-width/2, start+length/2, width, width, length+1),
        ])
        parent = name
    return orange


if __name__ == "__main__":
    model().save("orange", COLORS, width=5, height=4, center=1.25)
