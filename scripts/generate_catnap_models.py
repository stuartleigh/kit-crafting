"""Rebuild CatNap's two Bedrock models and their original pixel textures with Pillow."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor, ImageDraw

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
SLOTS = ["fur", "shadow", "ear", "muzzle", "mouth", "eyes", "metal", "rib", "claw"]
PLUSH = ["#9855c5", "#694193", "#d99add", "#b575d2", "#24172f", "#fff4ce",
         "#ffc755", "#ab68c9", "#725189"]
NIGHTMARE = ["#777773", "#454548", "#716a78", "#85847e", "#090a0b", "#efeede",
             "#a79c80", "#93918a", "#c3bfb3"]


def cube(x, y, z, w, h, d, material):
    index = SLOTS.index(material)
    return {"origin": [x, y, z], "size": [w, h, d],
            "uv": [(index % 4) * 64, (index // 4) * 64]}


def save_skin(name, colors):
    image = Image.new("RGB", (256, 256))
    rng = Random(107)
    for index, hex_color in enumerate(colors):
        rgb = ImageColor.getrgb(hex_color)
        tile = Image.new("RGB", (64, 64))
        for y in range(64):
            for x in range(64):
                shade = rng.randrange(-6, 7)
                if index < 4 and (x - y // 2) % 7 == 0 and y % 5 < 3:
                    shade += 10
                tile.putpixel((x, y), tuple(max(0, min(255, c + shade)) for c in rgb))
        image.paste(tile, (64 * (index % 4), 64 * (index // 4)))
    if name == "catnap_hallucination":
        # Paint the socket and pupil on one surface so they stay aligned in profile.
        tile = image.crop((192, 0, 224, 32))
        draw = ImageDraw.Draw(tile)
        draw.rounded_rectangle((2, 2, 29, 29), radius=8, fill=colors[SLOTS.index("mouth")])
        draw.rectangle((12, 12, 19, 19), fill=colors[SLOTS.index("eyes")])
        image.paste(tile, (80, 144))
    image.save(RP / f"textures/entity/{name}.png")


def hanging_jaw(head_y):
    # The outer shell narrows in steps around a recessed, nearly black throat.
    top = head_y + 5
    cubes = []
    for width, height, depth in [(13, 2, 4), (11.6, 2, 3.8), (10, 3, 3.5),
                                 (8.4, 4, 3.2), (7, 5, 3), (5.8, 5, 2.8),
                                 (4.8, 4, 2.6), (4, 1.5, 2.4)]:
        bottom = top - height
        rim = 0.6
        cubes.extend([
            cube(-width/2, bottom, -14, width, height, depth, "muzzle"),
            cube(-width/2 + rim, bottom, -14.55, width - 2*rim, height, 0.6, "mouth"),
            cube(-width/2, bottom, -14.8, rim, height, 1, "muzzle"),
            cube(width/2 - rim, bottom, -14.8, rim, height, 1, "muzzle"),
        ])
        top = bottom
    cubes.append(cube(-1.7, top-0.6, -14.8, 3.4, 0.65, 2.6, "muzzle"))
    return {"name": "jaw", "parent": "head", "pivot": [0, head_y+5, -13], "cubes": cubes}


def build_model(name, nightmare):
    # Bone pivots and cube coordinates are in sixteenths of a block.
    shoulder = 25 if nightmare else 16
    hip = 18 if nightmare else 14
    head_y = shoulder + 1
    leg_w = 2 if nightmare else 4
    torso = [cube(-4.5, shoulder - 4, -7, 9, 9, 9, "fur"),
             cube(-3, hip - 2, 0, 6, 6, 10, "shadow"),
             cube(-4, hip - 3, 7, 8, 7, 7, "fur")]
    if nightmare:
        torso[0] = cube(-2.8, shoulder - 3, -7, 5.6, 6, 9, "shadow")
        torso.append(cube(-2, hip + 2, 0, 4, shoulder - hip + 1, 5, "shadow"))
        for z in (-6, -3, 0):
            torso.extend([cube(-5, shoulder - 2, z, 1, 6, 1.4, "rib"),
                          cube(4, shoulder - 2, z, 1, 6, 1.4, "rib"),
                          cube(-5, shoulder + 4, z, 10, 1, 1.4, "rib"),
                          cube(-4.8, shoulder - 3, z, 2.2, 1.5, 1.4, "rib"),
                          cube(2.6, shoulder - 3, z, 2.2, 1.5, 1.4, "rib")])
    else:
        torso.append(cube(-4, hip - 3, -1, 8, 8, 11, "fur"))

    bones = [{"name": "body", "pivot": [0, shoulder, 0], "cubes": torso}]
    chin_height = 0 if nightmare else 3
    head = [cube(-6, head_y + chin_height, -13, 12, 9 - chin_height, 8, "fur"),
            cube(-5, head_y + 9, -12, 10, 1, 6, "fur")]
    if not nightmare:
        head.extend([cube(-5, head_y + 3, -13.5, 10, 1.2, 1, "mouth"),
                     cube(-4.8, head_y + 2.7, -12.9, 9.6, 0.3, 7, "mouth"),
                     cube(-1, head_y + 4.2, -14.5, 2, 1.2, 1.5, "shadow")])
    for side, sign in (("left", 1), ("right", -1)):
        def face(x, y, z, w, h, d, color):
            return cube(x if sign == 1 else -x-w, head_y+y, z, w, h, d, color)
        if nightmare:
            eye = face(0.35, 5.05, -14, 5.35, 4.4, 1.4, "muzzle")
            eye["uv"] = {side: {"uv": [192, 0], "uv_size": [5, 4]}
                         for side in ("east", "west", "up", "down", "south")}
            eye["uv"]["north"] = {"uv": [80, 144], "uv_size": [32, 32]}
            head.extend([eye, face(6, 4.2, -14, 1.2, 2.2, 2, "muzzle")])
        else:
            head.extend([face(2, 5.4, -13.4, 3.1, 2.8, 1, "mouth"),
                         face(3, 6.2, -13.65, 1.4, 1.2, 0.6, "eyes"),
                         face(0.5, 3.4, -14, 3.5, 1.5, 1.5, "muzzle"),
                         face(4.4, 3, -13.6, 1, 1.7, 0.8, "mouth")])
        ear = [face(2, 8.5, -11, 4.5, 2.5, 3, "fur"),
               face(3.4, 11, -10.8, 3, 2.5, 2.6, "fur"),
               face(4.7, 13.5, -10.5, 1.5, 2.5, 2, "fur"),
               face(3.7, 10, -11.2, 1.8, 2.5, 0.7, "ear")]
        bones.append({"name": f"{side}_ear", "parent": "head", "pivot": [sign*4, head_y+9,-10],
                      "cubes": ear})

    bones.append({"name": "head", "parent": "body", "pivot": [0, head_y+2, -6],
                  "cubes": head, "locators": {"breath": [0, head_y+2, -15]}})
    if nightmare:
        bones.append(hanging_jaw(head_y))
    else:
        bones.append({"name": "jaw", "parent": "head", "pivot": [0, head_y + 3, -6],
                      "cubes": [cube(-6, head_y, -13, 12, 2.6, 8, "fur"),
                                cube(-5, head_y + 1.2, -13.5, 10, 1.5, 7, "mouth"),
                                cube(-4, head_y + 2.7, -13.2, 1, 0.8, 1, "eyes"),
                                cube(3, head_y + 2.7, -13.2, 1, 0.8, 1, "eyes")]})

    # The pendant's stepped silhouette has an open notch on its right side.
    bones.append({"name": "moon", "parent": "body", "pivot": [0, shoulder, -7.5], "cubes": [
        cube(-0.4, shoulder-2, -7.8, 0.8, 3, 0.8, "metal"),
        cube(-1.3, shoulder-3, -8.2, 2.2, 1, 1, "metal"),
        cube(-2.1, shoulder-5.2, -8.2, 1.2, 2.5, 1, "metal"),
        cube(-1.5, shoulder-6.3, -8.2, 2.8, 1.3, 1, "metal"),
        cube(1, shoulder-5.7, -8.2, 1, 1.2, 1, "metal")]})
    for side, sign in (("left", 1), ("right", -1)):
        for end, height, z in (("front", shoulder, -4.5), ("back", hip, 10.5)):
            x = sign * (4.2 if nightmare else 3.6)
            knee = height // 2
            bones.append({"name": f"{side}_{end}_leg", "parent": "body", "pivot": [x, height, z],
                          "cubes": [cube(x-leg_w/2, knee-1, z-1, leg_w, height-knee+2, 3, "fur"),
                                    cube(x-leg_w/2, 2, z, leg_w, knee-1, 2.6, "shadow"),
                                    cube(x-2, 0, z-2.8, 4, 2.7, 6, "shadow")]})
            if nightmare:
                for offset in (-1.5, 0, 1.5):
                    bones[-1]["cubes"].append(cube(x+offset-0.4, 0, z-5, 0.8, 1, 3, "claw"))
    bones.extend([
        {"name":"tail", "parent":"body", "pivot":[0,hip,13], "cubes":[
            cube(-1.5,hip-1,13,3,3,9,"fur"), cube(-1.5,hip,20,3,4,3,"fur")]},
        {"name":"tail_tip", "parent":"tail", "pivot":[0,hip+2,21], "cubes":[
            cube(-1.5,hip+2,20,3,8,3,"fur"), cube(-1.5,hip+9,17,3,3,6,"shadow")]}])
    geometry = {"format_version": "1.12.0", "minecraft:geometry": [{
        "description": {"identifier": f"geometry.poppy_playtime_kit.{name}", "texture_width": 256,
                        "texture_height": 256, "visible_bounds_width": 5, "visible_bounds_height": 4,
                        "visible_bounds_offset": [0, 1.5, 0]}, "bones": bones}]}
    (RP / f"models/entity/{name}.geo.json").write_text(json.dumps(geometry, indent=2)+"\n")


if __name__ == "__main__":
    for name, colors in (("catnap", PLUSH), ("catnap_hallucination", NIGHTMARE)):
        save_skin(name, colors)
        build_model(name, name == "catnap_hallucination")
    puff = Image.new("RGBA", (16, 16))
    draw = ImageDraw.Draw(puff)
    for bounds in [(1, 6, 9, 12), (4, 2, 11, 12), (7, 5, 14, 13)]:
        draw.ellipse(bounds, fill=(191, 48, 68, 110))
    draw.ellipse((5, 5, 11, 10), fill=(226, 83, 98, 125))
    puff.save(RP / "textures/particle/catnap_breath.png")
