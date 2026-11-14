"""Generate Battleaxe definitions, recipes and original pixel icons using stdlib.

The editable pixel mask follows this repository's procedural texture workflow.
No vanilla artwork is copied. Ordinary builds use the checked-in generated files.
"""
import argparse
import json
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
# Bedrock/Education axe damage includes the player's one-point base attack.
# tier: (normal total damage, durability, mining speed, enchantability, ingredient, palette)
TIERS = {
    "wooden": (4, 59, 2, 15, {"tag": "minecraft:planks"},
               ("49321e", "76502d", "a77b44", "d1ac70")),
    "stone": (5, 131, 4, 5, {"tag": "minecraft:stone_tool_materials"},
              ("343638", "686b6d", "96999b", "c8cbcc")),
    "copper": (5, 190, 5, 13, {"item": "minecraft:copper_ingot"},
               ("633425", "a05236", "d78255", "f6b17b")),
    "iron": (6, 250, 6, 14, {"item": "minecraft:iron_ingot"},
             ("45404a", "86818c", "c3c3c3", "f4f4f4")),
    "golden": (4, 32, 12, 22, {"item": "minecraft:gold_ingot"},
               ("684b13", "b78a20", "f5cf42", "fff29c")),
    "diamond": (7, 1561, 8, 10, {"item": "minecraft:diamond"},
                ("123f3b", "167b72", "35cbbb", "a0f7e8")),
    "netherite": (8, 2031, 9, 15, {"item": "minecraft:netherite_ingot"},
                  ("262129", "44383f", "66565b", "9b8587")),
}


def encoded(value):
    return (json.dumps(value, indent=2) + "\n").encode()


def icon(palette):
    """Rotate a symmetric two-blade mask onto a diagonal wooden handle."""
    palette = [tuple(bytes.fromhex(color)) + (255,) for color in palette]
    shape = set()
    for y, xs in {1: range(2, 3), 2: range(2, 4), 3: range(1, 7),
                  4: range(1, 7), 5: range(1, 7), 6: range(1, 7),
                  7: range(2, 4), 8: range(2, 3)}.items():
        for x in xs:
            shape.update(((x, y), (15 - x, y)))
    pixels = bytearray(32 * 32 * 4)

    def put(x, y, color):
        # Two-pixel diamonds join without holes after the 45-degree rotation.
        px, py = 15 + x - y, x + y
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            start = ((py + dy) * 32 + px + dx) * 4
            pixels[start:start + 4] = bytes(color)

    for y in range(2, 16):
        for x in (7, 8):
            color = (83, 53, 28, 255) if x == 8 else (172, 126, 66, 255)
            if y in (9, 12, 15):
                color = (62, 42, 27, 255)
            put(x, y, color)
    for x, y in sorted(shape, key=lambda p: (p[1], p[0])):
        edge = any((x + dx, y + dy) not in shape
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        shade = 0 if edge else (3 if y == 4 else (2 if x < 7 else 1))
        put(x, y, palette[shade])
    # Metal collar at the centre of the two heads.
    for y in (3, 4, 5, 6):
        for x in (7, 8):
            put(x, y, palette[2 if x == 7 else 1])

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff))

    scanlines = b"".join(b"\0" + pixels[y * 128:(y + 1) * 128] for y in range(32))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 32, 32, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(scanlines, 9)) + chunk(b"IEND", b""))


def generate():
    files = {}
    for tier, (damage, durability, speed, enchantability, ingredient, palette) in TIERS.items():
        name = f"{tier}_battleaxe"
        identifier = f"kit_crafting:{name}"
        components = {
            "minecraft:display_name": {"value": f"item.{identifier}.name"},
            "minecraft:icon": {"textures": {"default": f"kit_crafting_{name}"}},
            "minecraft:max_stack_size": 1,
            "minecraft:hand_equipped": True,
            # Subtract base attack AFTER doubling total damage, not before.
            "minecraft:damage": 2 * damage - 1,
            "minecraft:durability": {"max_durability": durability},
            "minecraft:enchantable": {"slot": "axe", "value": enchantability},
            "minecraft:digger": {"use_efficiency": True, "destroy_speeds": [{
                "block": {"tags": "query.any_tag('wood', 'minecraft:is_hatchet_item_destructible')"},
                "speed": speed,
            }]},
            "minecraft:tags": {"tags": ["minecraft:is_axe", "minecraft:is_tool", f"minecraft:{tier}_tier"]},
        }
        if tier == "netherite":
            components["minecraft:fire_resistant"] = True
        files[ROOT / f"kit_crafting_bp/items/{name}.json"] = encoded({
            # 1.26.0 allows damage above the older component's restricted range.
            "format_version": "1.26.0",
            "minecraft:item": {
                "description": {"identifier": identifier, "menu_category": {"category": "equipment"}},
                "components": components,
            },
        })
        files[ROOT / f"kit_crafting_bp/recipes/{name}.json"] = encoded({
            "format_version": "1.20.10",
            "minecraft:recipe_shaped": {
                "description": {"identifier": identifier},
                "tags": ["crafting_table"],
                "pattern": ["M M", "MSM", " S "],
                "key": {"M": ingredient, "S": {"item": "minecraft:stick"}},
                "unlock": {"context": "AlwaysUnlocked"},
                "result": {"item": identifier, "count": 1},
            },
        })
        files[ROOT / f"kit_crafting_rp/textures/items/{name}.png"] = icon(palette)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for path, content in generate().items():
        if args.check:
            if not path.exists() or path.read_bytes() != content:
                raise SystemExit("Battleaxe data is stale. Run python3 scripts/generate_battleaxes.py.")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    print(f"Battleaxes: {len(TIERS)} tiers ({'verified' if args.check else 'generated'})")


if __name__ == "__main__":
    main()
