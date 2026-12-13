# /// script
# dependencies = ["nbtlib==2.0.4"]
# ///
"""Rebuild Kit's Toy Factory with 'uv run scripts/generate_toy_factory.py'."""

import json
from collections import deque
from itertools import product
from math import ceil
from pathlib import Path

from nbtlib import Byte, Compound, File, Int, List, Short, String

PACK = Path(__file__).resolve().parents[1] / "poppy_playtime_kit_bp"
OUTPUT = PACK / "structures/poppy_playtime_kit/toy_factory.mcstructure"
WIDTH, HEIGHT, DEPTH = 29, 24, 37
CHEST = (4, 3, 21)
TOYS = {
    (11, 2, 7): "pj_pug_a_pillar",
    (17, 2, 7): "kissy_missy",
    (22, 2, 8): "friendly_doey",
    (5, 2, 7): "miss_delight",
    (11, 2, 14): "mommy_long_legs",
    (23, 2, 14): "huggy_wuggy",
    (18, 2, 21): "catnap",
    (4, 2, 26): "catnap_hallucination",
    (4, 2, 32): "angry_mommy_long_legs",
    (24, 2, 30): "monster_doey",
    (14, 2, 29): "prototype",
}
RED, BLUE, NAVY = "red_concrete", "light_blue_concrete", "blue_concrete"
WHITE, YELLOW, BLACK = "white_concrete", "yellow_concrete", "black_concrete"
TEAL, PINK, GREEN = "cyan_concrete", "pink_concrete", "lime_concrete"
GLASS, LIGHT = "light_blue_stained_glass", "sea_lantern"
STEEL, GRAY = "iron_block", "gray_concrete"
blocks = {}


def box(x, y, z, x2, y2, z2, block):
    assert 0 <= x <= x2 < WIDTH and 0 <= y <= y2 < HEIGHT and 0 <= z <= z2 < DEPTH
    for pos in product(range(x, x2 + 1), range(y, y2 + 1), range(z, z2 + 1)):
        blocks[pos] = block


def shell():
    # Leave the terrain outside the walls and entrance path untouched.
    box(1, 0, 4, 27, 1, 23, "stone_bricks")
    box(1, 2, 4, 27, 2, 23, "smooth_stone")
    box(1, 3, 4, 27, 10, 23, RED)
    box(2, 3, 5, 26, 10, 22, "air")
    for x in (1, 27):
        for z in (6, 12, 18):
            box(x, 4, z, x, 9, z + 3, GLASS)
            box(x, 7, z, x, 7, z + 3, WHITE)
            box(x, 3, z, x, 3, z + 3, NAVY)
        for z in (4, 10, 16, 22):
            box(x, 3, z, x, 10, z, BLUE)
    for x in (3, 11, 19):
        box(x, 5, 23, x + 5, 9, 23, GLASS)
        box(x, 7, 23, x + 5, 7, 23, WHITE)
    for x in (2, 21):
        box(x, 3, 3, x + 5, 10, 4, BLUE)
        box(x + 1, 4, 3, x + 4, 9, 4, GLASS)
        box(x + 1, 6, 3, x + 4, 6, 4, WHITE)
        box(x, 3, 2, x + 5, 3, 2, NAVY)
        box(x, 10, 2, x + 5, 10, 2, YELLOW)
        box(x, 0, 3, x + 5, 2, 3, "stone_bricks")
    box(0, 11, 3, 28, 11, 24, WHITE)
    box(0, 12, 3, 28, 12, 24, NAVY)
    for x in (4, 12, 20):
        box(x, 11, 13, x + 4, 12, 19, GLASS)
        for z in (7, 11, 15, 20):
            box(x, 10, z, x + 3, 10, z, LIGHT)
    for x in (3, 23):
        box(x - 1, 13, 19, x + 3, 14, 23, GRAY)
        for y in range(15, 23):
            box(x, y, 20, x + 2, y, 22, RED if y % 4 in (3, 0) else WHITE)
        box(x - 1, 23, 19, x + 3, 23, 23, GRAY)
        box(x + 1, 15, 21, x + 1, 23, 21, BLACK)


def entrance():
    box(9, 0, 0, 19, 1, 3, "stone_bricks")
    box(9, 3, 0, 19, 8, 3, "air")
    for x in range(9, 20):
        for z in range(14):
            blocks[x, 2, z] = YELLOW if x in (9, 19) else (WHITE, BLUE)[(x + z) % 2]
    box(10, 3, 3, 18, 8, 4, YELLOW)
    box(11, 3, 3, 17, 7, 4, "air")
    for x in range(9, 20):
        stripe = RED if x % 2 else WHITE
        box(x, 8, 1, x, 8, 3, stripe)
        blocks[x, 7, 1] = stripe
    for x in (9, 19):
        box(x, 3, 2, x, 7, 3, NAVY)
        box(x, 5, 1, x, 6, 1, LIGHT)

    # The sign faces north, so its left edge is on the east (+X) side.
    box(6, 9, 2, 22, 15, 5, YELLOW)
    box(7, 10, 2, 21, 14, 2, NAVY)
    letters = [
        ("111", "010", "010", "010", "010"),
        ("111", "101", "101", "101", "111"),
        ("101", "101", "010", "010", "010"),
        ("111", "100", "111", "001", "111"),
    ]
    for i, letter in enumerate(letters):
        for row, pixels in enumerate(letter):
            for col, pixel in enumerate(pixels):
                if pixel == "1":
                    blocks[21 - 4 * i - col, 14 - row, 1] = LIGHT

    # Giant duck, with stepped cheeks, an orange bill and a raised tail.
    box(10, 13, 6, 18, 16, 13, YELLOW)
    box(11, 17, 5, 17, 18, 12, YELLOW)
    box(11, 19, 4, 17, 22, 10, YELLOW)
    box(12, 23, 5, 16, 23, 9, YELLOW)
    box(12, 19, 2, 16, 19, 4, "orange_concrete")
    box(12, 16, 14, 16, 18, 14, YELLOW)
    for x in (12, 16):
        blocks[x, 21, 4] = BLACK
    for x in (9, 19):
        box(x, 15, 8, x, 16, 12, "gold_block")


def present(x, z, color, ribbon):
    box(x, 3, z, x + 2, 4, z + 2, color)
    box(x + 1, 3, z, x + 1, 4, z + 2, ribbon)
    box(x, 3, z + 1, x + 2, 4, z + 1, ribbon)
    blocks[x + 1, 5, z + 1] = ribbon


def workshop():
    # Open workshop and wrapping bays on either side of the entrance hall.
    box(2, 3, 11, 26, 9, 11, TEAL)
    box(10, 3, 11, 18, 8, 11, YELLOW)
    box(11, 3, 11, 17, 7, 11, "air")
    for x in (8, 20):
        box(x, 3, 5, x, 9, 10, BLUE)
        box(x, 3, 6, x, 7, 9, "air")
    present(22, 5, GREEN, RED)
    present(24, 8, PINK, YELLOW)
    box(2, 3, 6, 2, 3, 8, "crafting_table")
    box(3, 3, 10, 7, 6, 10, "bookshelf")
    # The passage around the end of the bookcase leads to a prize room.
    box(2, 3, 10, 2, 5, 11, "air")
    box(8, 3, 12, 8, 10, 22, TEAL)
    box(2, 3, 14, 5, 7, 14, "bookshelf")
    present(2, 16, NAVY, YELLOW)
    present(5, 20, RED, WHITE)
    box(3, 2, 20, 4, 2, 21, "gold_block")
    blocks[CHEST] = "chest"


def assembly_line():
    # Hazard stripes flank the rollers. Three toy robots in stages of assembly.
    for x in range(10, 26):
        for z in (16, 20):
            blocks[x, 3, z] = (YELLOW, BLACK)[x % 2]
        box(x, 3, 17, x, 3, 19, GRAY if x % 2 else "polished_andesite")
    for stage, x in enumerate((12, 18, 23)):
        for dx in (-1, 1):
            blocks[x + dx, 4, 18] = NAVY
            if stage:
                blocks[x + 2 * dx, 5, 18] = STEEL
        box(x - 1, 5, 18, x + 1, 5, 18, BLUE)
        blocks[x, 5, 18] = RED
        if stage == 2:
            box(x - 1, 6, 18, x + 1, 7, 18, YELLOW)
            for dx in (-1, 1):
                blocks[x + dx, 7, 18] = BLACK
            blocks[x, 8, 18] = RED
    box(10, 10, 18, 25, 10, 18, YELLOW)
    box(18, 8, 18, 18, 9, 18, STEEL)
    box(16, 8, 18, 20, 8, 18, GRAY)
    for x in (16, 20):
        blocks[x, 7, 18] = STEEL


def testing_hall():
    # Twelve clear blocks above the central floor for the nine-block Prototype.
    box(1, 0, 24, 27, 1, 35, "stone_bricks")
    box(1, 2, 24, 27, 2, 35, "smooth_stone")
    box(1, 3, 24, 27, 14, 35, TEAL)
    box(2, 3, 24, 26, 14, 34, "air")
    box(1, 13, 23, 27, 14, 23, TEAL)
    box(0, 15, 23, 28, 15, 36, YELLOW)
    box(0, 16, 23, 28, 16, 36, NAVY)
    box(10, 15, 26, 18, 16, 32, GLASS)
    for x in (1, 27):
        box(x, 5, 26, x, 12, 33, GLASS)
        box(x, 8, 26, x, 8, 33, WHITE)
    for x in (4, 14, 24):
        box(x - 2, 5, 35, x + 2, 12, 35, GLASS)
        for z in (25, 33):
            box(x - 1, 14, z, x + 1, 14, z, LIGHT)
    # Observation windows and smaller doors keep the biggest toy in its hall.
    for x in (7, 21):
        box(x, 3, 24, x, 14, 34, GRAY)
        box(x, 4, 25, x, 11, 33, GLASS)
        box(x, 3, 27, x, 8, 31, YELLOW)
        box(x, 3, 28, x, 7, 30, "air")
    box(10, 3, 23, 16, 8, 23, YELLOW)
    box(11, 3, 23, 15, 7, 23, "air")
    for x in range(9, 20):
        for z in (24, 34):
            blocks[x, 2, z] = (YELLOW, BLACK)[x % 2]


def check_access():
    """Check the routes a two-block-tall player can walk without jumping."""
    def clear(x, z):
        return (blocks.get((x, 2, z)) not in (None, "air")
                and blocks.get((x, 3, z)) == blocks.get((x, 4, z)) == "air")

    path = deque([(14, 0)])
    reachable = set()
    while path:
        x, z = path.popleft()
        if (x, z) in reachable or not clear(x, z):
            continue
        reachable.add((x, z))
        path.extend([(x - 1, z), (x + 1, z), (x, z - 1), (x, z + 1)])

    cx, cy, cz = CHEST
    assert blocks[CHEST] == "chest" and blocks[cx, cy + 1, cz] == "air"
    for stop in [(4, 7), (23, 8), (23, 15), (14, 21), (cx, cz - 1)]:
        assert stop in reachable, f"Blocked path to {stop}"
    tile = json.loads((PACK / "blocks/toy_tile.json").read_text())["minecraft:block"]
    states = tile["description"]["states"]["poppy_playtime_kit:toy"]
    assert sorted(TOYS.values()) == sorted(states) == sorted(p.stem for p in (PACK / "entities").glob("*.json"))
    for (x, y, z), toy in TOYS.items():
        assert (x, z) in reachable, f"Blocked path to {toy}"
        entity = json.loads((PACK / "entities" / f"{toy}.json").read_text())["minecraft:entity"]
        bounds = entity["components"]["minecraft:collision_box"]
        radius = ceil((bounds["width"] - 1) / 2)
        for dx, dz in product(range(-radius, radius + 1), repeat=2):
            for dy in range(1, ceil(bounds["height"]) + 1):
                assert blocks[x + dx, y + dy, z + dz] == "air", f"No room for {toy}"


def prize_chest():
    items = [Compound({"Name": String("minecraft:" + name), "Slot": Byte(slot),
                       "Count": Byte(count), "Damage": Short(0), "WasPickedUp": Byte(0)})
             for name, slot, count in [("bone", 11, 8), ("lead", 13, 1), ("cookie", 15, 6)]]
    x, y, z = CHEST
    return Compound({"block_entity_data": Compound({
        "id": String("Chest"), "x": Int(x), "y": Int(y), "z": Int(z),
        "isMovable": Byte(1), "Items": List[Compound](items),
    })})


def save():
    # Bedrock stores Z fastest. -1 preserves the existing block, unlike air.
    palette = List[Compound]()
    lookup = {}
    indices = []
    positions = Compound()
    for pos in product(range(WIDTH), range(HEIGHT), range(DEPTH)):
        name = blocks.get(pos)
        if pos == CHEST:
            positions[str(len(indices))] = prize_chest()
        if pos in TOYS:
            # Schedule the first tick for both world generation and /structure load.
            palette.append(Compound({
                "name": String("poppy_playtime_kit:toy_tile"),
                "states": Compound({"poppy_playtime_kit:toy": String(TOYS[pos])}),
                "version": Int(18168865),
            }))
            positions[str(len(indices))] = Compound({
                "tick_queue_data": List[Compound]([Compound({"tick_delay": Int(20)})]),
            })
            indices.append(len(palette) - 1)
            continue
        if name and name not in lookup:
            lookup[name] = len(palette)
            states = Compound()
            if name == "chest":
                states["minecraft:cardinal_direction"] = String("north")
            palette.append(Compound({"name": String("minecraft:" + name),
                                     "states": states, "version": Int(18168865)}))
        indices.append(lookup.get(name, -1))
    default = Compound({
        "block_palette": palette,
        "block_position_data": positions,
    })
    structure = Compound({
        "block_indices": List[List[Int]]([List[Int](indices), List[Int]([-1] * len(indices))]),
        "entities": List[Compound](),
        "palette": Compound({"default": default}),
    })
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    File({"format_version": Int(1), "size": List[Int]([WIDTH, HEIGHT, DEPTH]),
          "structure_world_origin": List[Int]([0, 0, 0]), "structure": structure},
         gzipped=False, byteorder="little").save(str(OUTPUT))


if __name__ == "__main__":
    shell()
    entrance()
    workshop()
    assembly_line()
    testing_hall()
    check_access()
    save()
