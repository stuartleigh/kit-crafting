"""Generate PJ's model, plush texture and crawl cycle. Requires Pillow only to regenerate."""
import json
from pathlib import Path
from random import Random

from PIL import Image, ImageColor

RP = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_rp"
NAME = "pj_pug_a_pillar"
COLORS = {
    "periwinkle": "#94A6EF", "purple": "#A375D0", "indigo": "#565498", "lilac": "#A69DE3",
    "muzzle": "#EFA8CF", "blush": "#D66AA3", "nose": "#453767", "mouth": "#45243F",
    "tongue": "#F182AD", "tooth": "#FFF1E6", "eye": "#231D32", "shoe": "#7454AA",
}


def cube(x, y, z, width, height, depth, color):
    tile = list(COLORS).index(color)
    return {"origin": [x, y, z], "size": [width, height, depth],
            "uv": [64 * (tile % 4), 64 * (tile // 4)]}


def write_json(path, data):
    (RP / path).write_text(json.dumps(data, indent=2) + "\n")


def build_texture():
    texture = Image.new("RGB", (256, 256))
    random = Random(729)
    for i, (material, color) in enumerate(COLORS.items()):
        rgb = ImageColor.getrgb(color)
        tile = Image.new("RGB", (64, 64))
        # Short diagonal stitches give the fur a pile distinct from the glossy face.
        plush = material in ("periwinkle", "purple", "lilac", "indigo")
        for y in range(64):
            for x in range(64):
                shade = random.randint(-5, 5)
                if plush and (x + y // 2) % 5 == 0 and y % 4 < 3:
                    shade += 11
                tile.putpixel((x, y), tuple(min(255, max(0, c + shade)) for c in rgb))
        texture.paste(tile, (64 * (i % 4), 64 * (i // 4)))
    texture.save(RP / f"textures/entity/{NAME}.png")


def build_model():
    head = [
        cube(-7, 6, -6, 14, 12, 10, "periwinkle"),
        cube(-6, 18, -5, 12, 1, 8, "periwinkle"),
        cube(-5, 5, -6, 10, 2, 8, "lilac"),
        cube(-5, 6.5, -7.5, 10, 4, 2, "mouth"),
        cube(0.5, 5.5, -8.3, 3, 2.5, 1.5, "tongue"),
        cube(-2.4, 11.3, -9.2, 4.8, 2.3, 2, "nose"),
        cube(-1.3, 10.5, -9.1, 2.6, 1.1, 1.5, "nose"),
    ]
    for sign in (-1, 1):
        def paired(x, y, z, w, h, d, color):
            return cube(x if sign == 1 else -x - w, y, z, w, h, d, color)
        head.extend([
            paired(5.1, 9.8, -6.6, 1.8, 2.5, 1.3, "blush"),
            paired(0.1, 9, -8.7, 5.6, 3.6, 3.2, "muzzle"),
            paired(3.2, 8, -7.9, 1, 1.5, 1, "tooth"),
            paired(2.1, 13, -7.1, 4.1, 4.7, 1.5, "lilac"),
            paired(2.35, 13.5, -7.7, 3.6, 3.9, 1.4, "eye"),
            paired(2.8, 15.8, -8, 1.2, 1.2, 0.6, "tooth"),
            paired(3.3, 12.4, -6.5, 1, 0.8, 0.6, "indigo"),
            paired(6.3, 13, -3, 2.8, 4.8, 5, "indigo"),
            paired(7.4, 9.5, -3.8, 2.7, 5.5, 4.6, "indigo"),
        ])
    bones = [{"name": "head", "pivot": [0, 10, 2], "cubes": head}]
    crawl = {}
    for i in range(7):
        z = 5 + i * 5
        width = [12, 13, 13, 12, 11, 10, 8][i]
        color = "purple" if i % 2 == 0 else "periwinkle"
        name = f"segment_{i + 1}"
        bones.append({"name": name, "pivot": [0, 8, z], "cubes": [
            cube(-width / 2, 4, z - 2.5, width, 7, 5, color),
            cube(1 - width / 2, 3, z - 2, width - 2, 9, 4, color),
            cube(2 - width / 2, 12, z - 1.8, width - 4, 1, 3.6, color),
            cube(1 - width / 2, 5, z + 2.5, width - 2, 5, 1, "indigo"),
        ]})
        wave = f"math.sin(variable.stride_phase - {i * 45})"
        crawl[name] = {"position": [f"0.65 * {wave}", f"0.4 * {wave}", 0]}
        for side, sign in (("left", 1), ("right", -1)):
            leg = f"{side}_leg_{i + 1}"
            ankle = sign * width / 2
            bones.append({"name": leg, "parent": name, "pivot": [ankle, 5, z], "cubes": [
                cube(ankle - 1, 1, z - 1, 2, 4.5, 2, "muzzle"),
                cube(ankle - 1.5, 0, z - 2.4, 3, 2, 4, "shoe"),
                cube(ankle - 1, 0.8, z - 3.4, 2, 1.8, 1.4, "shoe"),
            ]})
            crawl[leg] = {"rotation": [f"{sign * 27} * {wave}", 0, 0]}
    write_json(f"models/entity/{NAME}.geo.json", {
        "format_version": "1.12.0", "minecraft:geometry": [{
            "description": {"identifier": f"geometry.poppy_playtime_kit.{NAME}",
                            "texture_width": 256, "texture_height": 256,
                            "visible_bounds_width": 6, "visible_bounds_height": 3,
                            "visible_bounds_offset": [0, 1, 0]}, "bones": bones}]})
    write_json(f"animations/{NAME}.animation.json", {
        "format_version": "1.8.0", "animations": {
            "animation.poppy_playtime_kit.pj.watch": {"loop": True, "bones": {"head": {
                "rotation": ["math.clamp(query.target_x_rotation, -12, 12)",
                             "math.clamp(query.target_y_rotation, -25, 25)",
                             "2 * math.sin(query.life_time * 70)"]}}},
            "animation.poppy_playtime_kit.pj.crawl": {"loop": True, "bones": crawl}}})


if __name__ == "__main__":
    build_texture()
    build_model()
