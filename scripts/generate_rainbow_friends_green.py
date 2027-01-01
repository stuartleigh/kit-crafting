# /// script
# dependencies = ["pillow"]
# ///
"""Rebuild Green with uv run scripts/generate_rainbow_friends_green.py."""
from functools import partial

from rainbow_friends_model import Model, box as cuboid

COLORS = {
    "green": "46b548", "lime": "5dcb51", "fern": "359b3f", "shadow": "207640",
    "eye": "fffcf0", "rim": "14251e", "ink": "0c0b15", "glint": "ffffff",
    "tongue": "f41736", "tip": "ff3441", "mouth": "240d22", "tooth": "fafbed",
}
box = partial(cuboid, COLORS)


def head():
    parts = [
        box("green", 0, 32, 0, 7.6, 1.2, 6.4),
        box("green", 0, 33, 1, 8, 5, 4.8),
        box("mouth", 0, 33.2, -2.5, 7.9, 4.8, 2.4),
        box("green", 0, 38, 0, 8.2, 8.5, 7.4),
        box("green", 0, 46.5, 0, 7.8, 1, 7),
        box("lime", 0, 47.5, 0, 6.6, 0.5, 6),
    ]
    # Offset the two rows of stepped teeth like the zigzag in the reference.
    for x in (-2.7, 0, 2.7):
        for i, w in enumerate((2.6, 1.7, 0.8)):
            parts.append(box("tooth", x, 37.35-i*0.65, -3.85, w, 0.65, 0.85))
    for x in (-1.35, 1.35):
        for i, w in enumerate((2.6, 1.7, 0.8)):
            parts.append(box("tooth", x, 33.15+i*0.65, -3.85, w, 0.65, 0.85))
    return parts


def eye(sign):
    x, y = sign*2.65, 42.7+sign*0.35
    parts = []
    for color, z, d, width, height in (("rim", -3.8, 2.8, 4.8, 6),
                                        ("eye", -4.7, 2.2, 4.3, 5.5),
                                        ("ink", -5.95, 0.55, 2.45, 3.25)):
        if color == "ink":
            x += sign*0.9
            y -= 0.55
        parts.append(box(color, x, y-height/2+0.75, z, width, height-1.5, d))
        for offset in (-height/2, height/2-0.75):
            parts.append(box(color, x, round(y+offset, 3), z, width-1.35, 0.75, d))
    parts.append(box("glint", x+0.4, round(y+0.55, 3), -6.25, 0.55, 0.55, 0.15))
    return parts


def model():
    green = Model()
    bone = green.bone
    bone("hips", None, [0, 12, 0], [
        box("green", 0, 11, 0, 17, 3.5, 4.7),
        box("green", 0, 14.5, 0, 13, 0.8, 4.4),
        box("green", 0, 15.3, 0, 8, 0.7, 4.3),
    ])
    bone("spine", "hips", [0, 15, 0], [
        box("green", 0, 14, 0, 5.5, 17, 5),
        box("green", 0, 28, 0, 6.5, 5, 5.5),
        box("fern", 0, 31, 0, 6, 3, 5.3),
    ])
    bone("head", "spine", [0, 32.5, 0], head())
    # The tip curls back up independently when the arms close.
    bone("tongue", "head", [0, 35.5, -4], [
        box("tongue", 0, 34.9, -5.2, 2.15, 1.2, 3.5),
        box("tongue", 1, 34.25, -7.35, 2.15, 1.4, 2.2),
        box("tongue", 1.75, 32.3, -8.2, 2.1, 2.6, 1.8),
    ])
    bone("tip", "tongue", [1.75, 32.6, -8.2], [
        box("tongue", 2.1, 31.5, -8.75, 2.1, 1.3, 2),
        box("tip", 2.9, 30.8, -10.3, 2, 1.4, 1.9),
        box("tip", 3.55, 31.4, -11.6, 1.8, 1.4, 1.4),
        box("tip", 3.75, 32.25, -12.25, 1.5, 1, 0.9),
    ])
    bone("arms", "spine", [0, 29.5, 0], [])
    for side, s in (("left", 1), ("right", -1)):
        bone(side+"_eye", "head", [s*2.65, 42.7+s*0.35, -4], eye(s))
        leg = s*7.15
        bone(side+"_leg", "hips", [leg, 12, 0], [
            box("green", leg, 1, 0, 4.2, 12.7, 4.4),
            box("fern", leg, 0, -0.55, 4.3, 1.5, 5.5),
            box("green", leg, 1, -1.9, 4.1, 1.3, 2.6),
        ])
        # Model each chain hanging straight down. The pose bends it up into a U.
        x = s*3.5
        bone(side+"_arm", "arms", [x, 29.5, 0], [
            box("green", x, 17, 0, 4.6, 14, 4.6),
            box("green", x, 30.8, 0, 3.8, 0.8, 3.8),
        ])
        bone(side+"_elbow", side+"_arm", [x, 18, 0], [
            box("green", x, 7.2, 0, 4.4, 12, 4.4),
        ])
        bone(side+"_wrist", side+"_elbow", [x, 8.5, 0], [
            box("green", x, 1.8, 0, 4.15, 8, 4.15),
        ])
        bone(side+"_hand", side+"_wrist", [x, 3, 0], [
            box("green", x, -1, 0, 4.9, 5, 3),
            box("lime", x+s*2.75, -1.7, -0.3, 1.35, 2.8, 1.8),
        ])
        fingers = []
        for offset, length in ((-1.85, 2.4), (-0.6, 3.3), (0.65, 3.75), (1.9, 3)):
            fingers.append(box("green", x+s*offset, -1-length, 0, 1, length+0.25, 1.9))
        bone(side+"_fingers", side+"_hand", [x, -1, 0], fingers)
    return green


if __name__ == "__main__":
    model().save("green", COLORS, width=6, height=5, center=1.5)
