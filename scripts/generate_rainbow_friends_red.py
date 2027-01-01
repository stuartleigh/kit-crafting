# /// script
# dependencies = ["pillow"]
# ///
"""Rebuild Red's Bedrock model and texture with uv run scripts/generate_rainbow_friends_red.py."""
from functools import partial

from rainbow_friends_model import Model, box as cuboid

# Each box unwrap fits in one 64px tile, including the full width of the head.
COLORS = {
    "red": "ed0b29", "scarlet": "ff2338", "crimson": "cf0928", "ruby": "ad0924",
    "eye": "fffdf7", "rim": "382031", "ink": "0c0d17", "glint": "ffffff",
    "coat": "e7eff6", "collar": "fafcff", "seam": "a3b6cc", "fold": "c3d1df",
    "suit": "393947", "tie": "565762", "leather": "1b1c29", "pen": "27c9df",
}
box = partial(cuboid, COLORS)


def head():
    # Shorter rows at the crown and chin give Red a rounded silhouette from all sides.
    parts = []
    for y, h, w, d, color in (
        (23, 1, 8, 7, "crimson"), (24, 1, 11, 9, "crimson"),
        (25, 2, 13, 11, "red"), (27, 5, 14, 12, "red"),
        (32, 2, 13, 11, "red"), (34, 1, 11, 9, "scarlet"), (35, 1, 8, 7, "scarlet"),
    ):
        parts.append(box(color, 0, y, 0, w, h, d-2))
        for s in (-1, 1):
            parts.append(box(color, 0, y, s*(d/2-0.5), w-3, h, 1))
    return parts


def eyes():
    parts = []
    for s in (-1, 1):
        # Stack the whites and outward-facing pupils in front of the dark rims.
        for y, h, w in ((26.9, 0.8, 3.6), (27.7, 0.8, 5.2), (28.5, 4.4, 6),
                        (32.9, 0.8, 5.2), (33.7, 0.8, 3.6)):
            parts.append(box("rim", s*4.45, y, -5.6, w, h, 2.8))
        for y, h, w in ((27.2, 0.8, 3), (28, 0.8, 4.6), (28.8, 3.8, 5.4),
                        (32.6, 0.8, 4.6), (33.4, 0.8, 3)):
            parts.append(box("eye", s*4.45, y, -6.65, w, h, 2.1))
        for y, h, w in ((28, 0.7, 2.4), (28.7, 4.2, 3.7), (32.9, 0.7, 2.4)):
            parts.append(box("ink", s*5.3, y, -7.85, w, h, 0.65))
        parts.append(box("glint", s*5.3+0.7, 31.7, -8.2, 0.7, 0.7, 0.1))
    return parts


def torso():
    parts = [
        box("red", 0, 21, 0, 3.6, 4, 3.6),
        box("coat", 0, 12, 0.3, 8, 10, 4.4),
        box("suit", 0, 12, -1.6, 4, 9, 1),
        box("ink", 0, 12, -2.1, 3, 0.75, 0.3),
        box("seam", 0, 12.1, -2.3, 0.9, 0.5, 0.2),
        box("crimson", 0, 18.5, -2.2, 3.6, 3.5, 0.4),
        box("leather", 0, 20.5, -2.5, 1.35, 1.25, 0.4),
        box("tie", 0, 16.5, -2.5, 1.1, 4, 0.45),
        box("tie", 0, 16, -2.5, 0.6, 0.5, 0.45),
    ]
    for s in (-1, 1):
        parts.append(box("coat", s*2.65, 12, -2, 2.7, 10, 1))
        # Notched lapels, stepped down to the waistcoat.
        for y, w in ((15, 0.6), (16, 1), (17, 1.4), (18, 1.9), (19, 1.35),
                     (20, 1.9), (21, 1.65)):
            x = s*(1.1 + w/2 + max(0, y-18)*0.13)
            parts.append(box("fold", x, y-0.2, -2.58, w+0.25, 1, 0.3))
            parts.append(box("collar", x, y, -2.8, w, 1, 0.32))
    return parts


def model():
    red = Model()
    bone = red.bone
    bone("hips", None, [0, 12, 0], [
        box("suit", 0, 10.4, 0, 7.4, 2.5, 4),
        box("fold", 0, 11, 1.95, 7.85, 2.25, 0.9),
    ])
    bone("torso", "hips", [0, 12, 0], torso())
    bone("head", "torso", [0, 28, 0], head())
    bone("eyes", "head", [0, 30.7, -6], eyes())
    for side, s in (("left", 1), ("right", -1)):
        arm = s*5.6
        bone(side+"_arm", "torso", [arm, 20.5, 0], [
            box("coat", arm, 15.55, 0, 3, 5.95, 4),
            box("fold", arm-s*1.4, 19.4, 0, 1.25, 1.9, 2.9),
            box("collar", arm, 21.5, 0, 2.6, 0.5, 3.5),
        ])
        bone(side+"_forearm", side+"_arm", [arm, 16, 0], [
            box("coat", arm, 11.5, 0, 3.1, 5, 4.1),
            box("fold", arm, 11, 0, 3.2, 0.5, 4.2),
            box("collar", arm, 10.3, 0, 3.2, 0.7, 4.2),
            box("leather", arm, 8.2, 0, 2.9, 2.1, 3.6),
            box("ink", arm, 8, -0.35, 2.7, 1.5, 3.3),
            box("leather", arm-s*1.25, 8.9, -1.35, 1, 1.2, 1.8),
        ])
        # Each half of the coat follows its leg, keeping the pockets clear of the knees.
        leg = s*1.95
        parts = [
            box("suit", leg, 1.5, 0, 3.65, 10.6, 4.1),
            box("leather", leg, 0.5, -0.7, 3.8, 1.6, 5.8),
            box("ink", leg, 0, -0.7, 3.85, 0.6, 5.9),
            box("coat", s*2.1, 5, 2.5, 4.1, 7, 0.8),
            box("coat", s*3.95, 5, 0, 0.8, 7, 4.4),
            box("coat", s*2.75, 5, -2.5, 3.2, 7, 0.8),
            box("fold", s*2.75, 8.1, -2.95, 2.6, 3, 0.25),
            box("collar", s*2.75, 8.4, -3.1, 2.3, 2.5, 0.25),
            box("seam", s*2.75, 10.9, -3.12, 2.4, 0.35, 0.28),
        ]
        if side == "left":
            parts.extend([box("pen", 3.3, 11.25, -3, 0.4, 1.15, 0.4),
                          box("red", 2.65, 11.25, -3, 0.4, 0.8, 0.4)])
        bone(side+"_leg", "hips", [leg, 12, 0], parts)

    return red


if __name__ == "__main__":
    model().save("red", COLORS, width=3, height=3, center=1.25)
