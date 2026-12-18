"""Build Gwi-ma's emissive fire, moving jaws and an orthographic model preview."""

import json
import math
from random import Random

from PIL import Image, ImageColor, ImageDraw

# Keep the original entity and resource IDs so saved bosses and eggs still resolve.
ID = "hollow_conductor"
# Each band of the atlas holds one projection in model space at two texels per unit.
# Cuboids share this projection so adjacent columns form a continuous flame.
FIRE, SMOKE, TEETH = 0, 160, 320
RAMP = ("25116a", "49108c", "7911ab", "ac06b7", "d309b9", "f516b7", "ff47c7", "ff89dc", "ffe3fa")
RAMP = [ImageColor.getrgb("#" + color) for color in RAMP]


def heat(value):
    value = min(max(value, 0), len(RAMP) - 1.001)
    i = int(value)
    rgb = tuple(round(a + (b - a) * (value - i)) for a, b in zip(RAMP[i], RAMP[i + 1]))
    # In entity_emissive the hottest pixels use the lowest nonzero alpha.
    return (*rgb, max(6, round(100 - 20 * value)))


def smile(x):
    return 14 + 0.0067 * x * x


def texture():
    atlas = Image.new("RGBA", (512, 512))
    noise = Random(441)
    for u in range(320):
        for v in range(160):
            x, y = (u - 160) / 2, (159 - v) / 2
            dy = y - smile(x)
            # Dark violet outer tips and a hot fuchsia core around the mouth.
            flicker = math.sin(0.64 * x - 0.31 * y) + 0.6 * math.sin(1.15 * x + 0.44 * y)
            fleck = 0.15 * flicker + noise.uniform(-0.16, 0.16)
            glow = 5.7 - abs(dy) * 0.148 - 0.00058 * x * x + fleck
            atlas.putpixel((u, v + FIRE), heat(glow))
            atlas.putpixel((u, v + SMOKE), heat(glow - 1.12 + 0.32 * flicker))
            atlas.putpixel((u, v + TEETH), heat(7.09 - abs(dy) * 0.18 + fleck + 0.22 * math.sin(x)))
    for i, color in enumerate(["6c025f", "ac028d", "da22cd", "f862eb", "741ad8"]):
        atlas.paste((*ImageColor.getrgb("#" + color), 14), (336, 16 * i, 352, 16 * i + 16))
    return atlas


def geometry():
    bones = []
    rng = Random(717)

    def bone(name, parent="body"):
        bones.append(dict(name=name, pivot=[0, 16, 0], cubes=[]))
        if parent:
            bones[-1]["parent"] = parent

    def box(x, y, z, w, h, d, band=FIRE, flat=None):
        # z is the front surface. Extrude the contour into the room behind it.
        left = x - w / 2
        u, v = int(160 + left * 2), int(band + 160 - 2 * (y + h))

        def face(a, b, width, height):
            return dict(uv=[a, b], uv_size=[width, height])

        if flat is not None:
            uv = {
                side: face(336, 16 * flat, 16, 16)
                for side in ("north", "south", "east", "west", "up", "down")
            }
        else:
            uv = dict(
                north=face(u, v, w * 2, h * 2),
                south=face(u, v, w * 2, h * 2),
                east=face(u, v, 2, h * 2),
                west=face(u + w * 2 - 2, v, 2, h * 2),
                up=face(u, v, w * 2, 2),
                down=face(u, v + h * 2 - 2, w * 2, 2),
            )
        bones[-1]["cubes"].append(dict(origin=[left, y, z], size=[w, h, d], uv=uv))

    bone("body", None)
    for x in range(-66, 67, 4):
        # A curved bank of fire. Its centre stays within the original hitbox.
        edge = abs(x)
        base = 3 + round(0.0032 * x * x) + rng.randrange(3) + max(0, edge - 48)
        peak = 30 + round(0.0047 * x * x) + rng.randrange(6)
        depth = 14 - round(0.0024 * x * x)
        box(x, base, -depth, 4, peak - base, depth * 2)
        if edge < 50:
            mid = round(smile(x))
            gap = 4 if edge < 36 else 2
            box(x, mid - gap, -depth - 1, 4, 2 * gap, 2, flat=1)
            box(x, mid - gap + 1, -depth - 2, 4, 2 * gap - 2, 2, flat=0)

    # Two interlocking rows of pink teeth. Each fang keeps its own stepped
    # point when the upper and lower arcs pull apart during the wind-up.
    for sign, part in [(1, "upper_jaw"), (-1, "lower_jaw")]:
        bone(part)
        for i, x in enumerate(range(-49, 50, 2)):
            mid = round(smile(x))
            edge = abs(x)
            depth = 18 - round(0.0024 * x * x)
            # Alternating triangular teeth of different lengths.
            tooth = (0, 2, 5, 2, 0, 1, 3, 1)[(i + (3 if sign < 0 else 0)) % 8]
            size = max(1, round((3 + tooth) * (1 - (edge / 53) ** 4)))
            point = tooth // 2
            bottom = mid - point if sign > 0 else mid - size
            box(x, bottom, -depth - (0.25 if sign > 0 else 0), 2, size + point, 5, TEETH)

    # Separate banks at different depths and phases, with tongues that
    # curl outwards at the ends rather than tracing a straight top edge.
    for bank in range(4):
        bone("flame_" + str(bank))
        for i in range(bank, 23, 4):
            x = (i - 11) * 6
            s = -1 if x < 0 else 1
            y = 25 + round(0.0043 * x * x)
            h = rng.randint(6, 14) + (4 if abs(x) > 48 else 0)
            z = -4 if bank % 2 == 0 else 1
            box(x, y, z, 6, h, 8, SMOKE)
            box(x + s * 2, y + h - 3, z + 1, 4, 6, 5, SMOKE)
            box(x + s * 4, y + h + 2, z + 2, 2, rng.randint(2, 5), 3, SMOKE)
        for s in (-1, 1):
            x = s * (12 + bank * 11)
            y = 3 + round(0.0032 * x * x)
            box(x, y, -7, 6, 7, 13)
            box(x - s * 2, y - 2, -4, 3, 5, 8)

    # Small detached sparks above the silhouette.
    for i in range(3):
        bone("embers_" + str(i))
        for j in range(6):
            x = (-1 if j % 2 else 1) * rng.randint(14, 75)
            y = round(0.004 * x * x) + rng.randint(41, 53)
            box(x, y, rng.randint(-6, 5), 1, rng.randint(1, 3), 1, flat=rng.choice([2, 3, 4]))
    return bones


def animations():
    # Idle and strike translations are additive. The jaws meet at 0.86 s,
    # when the behavior pack applies damage (1.2 s * 72%).
    def wave(x, y, phase, cycles):
        keys = {}
        for i in range(17):
            theta = 2 * math.pi * cycles * i / 16 + phase
            keys[str(i / 8)] = [round(x * math.cos(theta), 2), round(y * math.sin(theta), 2), 0]
        return dict(position=keys)

    drift = {"body": wave(0, 1.4, 0, 1)}
    for i in range(4):
        drift[f"flame_{i}"] = wave(1.2, 2.25, 1.57 * i, 2 + i % 2)
    for i in range(3):
        drift[f"embers_{i}"] = wave(3, 5, 2.1 * i, 1 + i % 2)
    strike = {
        "body": {"position": {"0.0": [0, 0, 0], "0.62": [0, 4, 3], "0.86": [0, -1, -8], "1.2": [0, 0, 0]}},
        "upper_jaw": {"position": {"0.0": [0, 0, 0], "0.62": [0, 6, 0], "0.86": [0, 0, 0], "1.2": [0, 0, 0]}},
        "lower_jaw": {
            "position": {"0.0": [0, 0, 0], "0.62": [0, -6, 0], "0.86": [0, 0, 0], "1.2": [0, 0, 0]}
        },
    }
    return {
        "animation.kitpop.gwi_ma.fire": dict(loop=True, animation_length=2, bones=drift),
        "animation.kitpop.gwi_ma.bite": dict(animation_length=1.2, bones=strike),
    }


def render(bones, atlas, clips, time, pad=0):
    """Sample the exported animation keys and draw the actual north faces."""

    def offset(name):
        dx, dy = 0, 0
        for clip in clips.values():
            keys = clip["bones"].get(name, {}).get("position")
            if not keys:
                continue
            t = time if clip.get("loop") else time - 0.5
            points = [(float(k), p) for k, p in keys.items()]
            for (a, one), (b, two) in zip(points, points[1:]):
                if a <= t <= b:
                    blend = (t - a) / (b - a)
                    dx += one[0] + blend * (two[0] - one[0])
                    dy += one[1] + blend * (two[1] - one[1])
                    break
        return dx, dy

    faces = []
    offsets = {None: (0, 0)}
    for bone in bones:
        px, py = offsets[bone.get("parent")]
        dx, dy = offset(bone["name"])
        offsets[bone["name"]] = px + dx, py + dy
        for cube in bone["cubes"]:
            x, y, z = cube["origin"]
            w, h, _ = cube["size"]
            uv = cube["uv"]["north"]
            u, v = uv["uv"]
            a, b = uv["uv_size"]
            patch = atlas.crop((u, v, u + a, v + b)).convert("RGB")
            pos = (pad + round(2 * (80 + x + px + dx)), pad + round(2 * (80 - y - h - py - dy)))
            faces.append((z, pos, patch.resize((2 * w, 2 * h), Image.Resampling.NEAREST)))
    image = Image.new("RGBA", (320 + 2 * pad, 164 + 2 * pad))
    for z, pos, patch in sorted(faces, key=lambda face: face[0], reverse=True):
        image.paste(patch, pos)
    return image


def build_gwi_ma(root):
    rp = root / "kit_pop_rp"
    atlas = texture()
    bones = geometry()
    desc = dict(
        identifier="geometry.kitpop." + ID,
        texture_width=512,
        texture_height=512,
        visible_bounds_width=13,
        visible_bounds_height=8,
        visible_bounds_offset=[0, 2, 0],
    )
    model = dict(description=desc, bones=bones)
    path = rp / f"models/entity/kitpop/{ID}.geo.json"
    data = {"format_version": "1.12.0", "minecraft:geometry": [model]}
    # One cube per line, as in the other generated Kit-Pop models.
    path.write_text(json.dumps(data, separators=(",", ":")).replace('{"origin":', '\n{"origin":') + "\n")
    atlas.save(rp / f"textures/entity/kitpop/{ID}.png")
    clips = animations()
    path = rp / "animations/gwi_ma.animation.json"
    path.write_text(json.dumps({"format_version": "1.8.0", "animations": clips}, indent=2) + "\n")
    frames = []
    for frame in range(40):
        face = render(bones, atlas, clips, frame / 20, pad=12)
        scene = Image.new("RGB", face.size)
        draw = ImageDraw.Draw(scene)
        for y in range(face.height):
            draw.line((0, y, face.width, y), (14 + y // 10, 13 + y // 12, 49 + y // 6))
        scene.paste(face, mask=face)
        frames.append(scene.resize((face.width * 3, face.height * 3), Image.Resampling.NEAREST))
    frames[0].save(
        root / "artifacts/kit-pop-gwi-ma.gif", save_all=True, append_images=frames[1:], duration=50, loop=0
    )
    return render(bones, atlas, clips, 0)
