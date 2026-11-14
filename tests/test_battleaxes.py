"""Battleaxe gameplay contracts and resources, including the distributable."""
from io import BytesIO
import json
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from generate_battleaxes import generate
from generate_chaos import generate as generate_chaos
from packs import MODS, ROOT, package


# Independent expected values: total hit damage, not the additive component.
EXPECTED = {
    "wooden": (8, {"tag": "minecraft:planks"}),
    "stone": (10, {"tag": "minecraft:stone_tool_materials"}),
    "copper": (10, {"item": "minecraft:copper_ingot"}),
    "iron": (12, {"item": "minecraft:iron_ingot"}),
    "golden": (8, {"item": "minecraft:gold_ingot"}),
    "diamond": (14, {"item": "minecraft:diamond"}),
    "netherite": (16, {"item": "minecraft:netherite_ingot"}),
}


class BattleaxeTests(unittest.TestCase):
    def test_generated_files_are_current(self):
        for path, data in generate().items():
            with self.subTest(path=path.name):
                self.assertEqual(path.read_bytes(), data)

    def test_total_damage_and_exact_material_recipe_for_every_tier(self):
        for tier, (damage, ingredient) in EXPECTED.items():
            with self.subTest(tier=tier):
                name = tier + "_battleaxe"
                item_doc = json.loads((ROOT / f"kit_crafting_bp/items/{name}.json").read_text())
                self.assertEqual(item_doc["format_version"], "1.26.0")
                item = item_doc["minecraft:item"]
                self.assertEqual(item["description"]["identifier"], f"kit_crafting:{name}")
                self.assertEqual(item["description"]["menu_category"]["category"], "equipment")
                c = item["components"]
                self.assertEqual(1 + c["minecraft:damage"], damage)
                self.assertEqual(c["minecraft:max_stack_size"], 1)
                self.assertTrue(c["minecraft:hand_equipped"])
                self.assertGreater(c["minecraft:durability"]["max_durability"], 0)
                self.assertEqual(c["minecraft:enchantable"]["slot"], "axe")
                self.assertEqual(c.get("minecraft:fire_resistant", False), tier == "netherite")
                recipe = json.loads((ROOT / f"kit_crafting_bp/recipes/{name}.json").read_text())["minecraft:recipe_shaped"]
                self.assertEqual(recipe["tags"], ["crafting_table"])
                self.assertEqual(recipe["pattern"], ["M M", "MSM", " S "])
                self.assertEqual(recipe["key"], {"M": ingredient, "S": {"item": "minecraft:stick"}})
                self.assertEqual(recipe["result"], {"item": f"kit_crafting:{name}", "count": 1})

    def test_each_battleaxe_has_a_chaos_recipe_and_matching_normal_reward(self):
        generated, _, _ = generate_chaos()
        for tier in EXPECTED:
            name = tier + "_battleaxe"
            recipe_path = ROOT / f"kit_crafting_bp/recipes/chaos/kit_crafting_{name}.json"
            self.assertEqual(recipe_path.read_bytes(), generated[recipe_path].encode())
            recipe = json.loads(recipe_path.read_text())["minecraft:recipe_shaped"]
            self.assertEqual(recipe["tags"], ["kit_crafting_chaos"])
            digest = recipe["result"]["item"].removeprefix("kit_crafting:chaos_result_")
            loot_path = ROOT / f"kit_crafting_bp/loot_tables/kit_crafting/chaos/normal_{digest}.json"
            loot = json.loads(loot_path.read_text())
            self.assertEqual(loot["pools"][0]["entries"][0]["name"], f"kit_crafting:{name}")

    def test_packaged_items_resolve_their_localized_names_and_transparent_icons(self):
        import shutil
        with TemporaryDirectory() as directory:
            root = Path(directory)
            for mod in MODS:
                for kind in ("bp", "rp"):
                    shutil.copytree(mod.pack_dir(ROOT, kind), mod.pack_dir(root, kind))
            package(root)
            mod = MODS[0]
            with ZipFile(root / f"dist/Kit-Crafting-{mod.version(root)}.mcaddon") as addon:
                with ZipFile(BytesIO(addon.read(f"Kit-Crafting-BP-{mod.version(root)}.mcpack"))) as bp, \
                     ZipFile(BytesIO(addon.read(f"Kit-Crafting-RP-{mod.version(root)}.mcpack"))) as rp:
                    atlas = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
                    language = rp.read("texts/en_US.lang").decode()
                    icons = set()
                    for tier in EXPECTED:
                        name = tier + "_battleaxe"
                        item = json.loads(bp.read(f"items/{name}.json"))["minecraft:item"]
                        c = item["components"]
                        self.assertIn(f'{c["minecraft:display_name"]["value"]}={tier.title()} Battleaxe', language)
                        icon_key = c["minecraft:icon"]["textures"]["default"]
                        png = rp.read(atlas[icon_key]["textures"] + ".png")
                        self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
                        self.assertEqual(struct.unpack(">IIBB", png[16:26]), (32, 32, 8, 6))
                        icons.add(png)
                    self.assertEqual(len(icons), 7)


if __name__ == "__main__":
    unittest.main()
