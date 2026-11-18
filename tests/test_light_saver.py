"""Offline Light Saver combat, sword loot and packaged-resource checks."""
from io import BytesIO
import json
from pathlib import Path
import shutil
import struct
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from packs import MODS, ROOT, package


def matches_filter(rule, families, has_health=True):
    if "all_of" in rule:
        return all(matches_filter(child, families, has_health) for child in rule["all_of"])
    if "any_of" in rule:
        return any(matches_filter(child, families, has_health) for child in rule["any_of"])
    assert rule["subject"] == "other"
    if rule["test"] == "has_component":
        assert rule["value"] == "minecraft:health"
        result = has_health
    elif rule["test"] == "is_family":
        result = rule["value"] in families
    else:
        raise AssertionError("Unexpected targeting filter: " + str(rule))
    return not result if rule.get("operator") == "!=" else result


class LightSaverTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.entity = json.loads((ROOT / "horror_kids_bp/entities/light_saver.json").read_text())["minecraft:entity"]
        cls.components = cls.entity["components"]

    def test_all_combat_target_types_except_light_savers(self):
        components = self.components
        for goal in ("nearest_attackable_target", "hurt_by_target"):
            rules = components["minecraft:behavior." + goal]["entity_types"]
            for families in ({"player"}, {"chicken", "mob"}, {"villager", "mob"},
                             {"zombie", "monster", "mob"}, {"vex", "monster", "mob"},
                             {"kraken", "monster", "mob"}, {"dragon", "monster", "mob"},
                             {"toorantula", "monster", "mob"}, {"unknown_custom_mob"}):
                with self.subTest(goal=goal, families=families):
                    self.assertTrue(any(matches_filter(r["filters"], families) for r in rules))
            family = set(components["minecraft:type_family"]["family"])
            self.assertFalse(any(matches_filter(r["filters"], family) for r in rules))
            for families in ({"item"}, {"projectile"}, {"xp_orb"}):
                self.assertFalse(any(matches_filter(r["filters"], families, False) for r in rules))

    def test_player_targeting_does_not_require_a_mob_health_component(self):
        # Players have native health; don't require their JSON component layout
        # to match ordinary mobs. Cover both first contact and retaliation.
        for goal in ("nearest_attackable_target", "hurt_by_target"):
            rules = self.components["minecraft:behavior." + goal]["entity_types"]
            with self.subTest(goal=goal):
                self.assertTrue(any(matches_filter(r["filters"], {"player"}, False) for r in rules))
                self.assertFalse(any(matches_filter(r["filters"], {"player", "light_saver"}, False)
                                     for r in rules))

    def test_native_vex_flight_charge_and_frail_stats(self):
        c = self.components
        self.assertEqual(self.entity["description"]["runtime_identifier"], "minecraft:vex")
        self.assertEqual(c["minecraft:physics"], {"has_collision": False, "has_gravity": False})
        self.assertIn("minecraft:movement.basic", c)
        self.assertIn("minecraft:navigation.walk", c)
        charge = c["minecraft:behavior.charge_attack"]
        self.assertGreater(charge["success_rate"], 0)
        self.assertGreater(charge["speed_multiplier"], 1)
        self.assertEqual(charge["min_distance"], 0)
        self.assertGreaterEqual(charge["max_distance"], c["minecraft:follow_range"]["value"])
        self.assertLess(c["minecraft:behavior.nearest_attackable_target"]["priority"], charge["priority"])
        self.assertEqual(c["minecraft:health"], {"value": 8, "max": 8})
        self.assertEqual(c["minecraft:attack"]["damage"], 6)
        self.assertNotIn("minecraft:equipment", c)  # No accidental sword damage bonus.
        self.assertNotIn("minecraft:burns_in_daylight", c)
        self.assertNotIn("minecraft:timer", c)

    def test_each_death_drops_both_undamaged_swords_without_looting_scaling(self):
        loot = json.loads((ROOT / "horror_kids_bp" / self.components["minecraft:loot"]["table"]).read_text())
        # Separate unconditional pools guarantee both items, rather than choosing
        # one entry from a shared pool. Only a fixed count function is allowed:
        # no random chance, damage, enchantments or Looting modifiers.
        self.assertEqual(set(loot), {"pools"})
        self.assertEqual(len(loot["pools"]), 2)
        drops = []
        for pool in loot["pools"]:
            self.assertEqual(set(pool), {"rolls", "entries"})
            self.assertEqual(pool["rolls"], 1)
            self.assertEqual(len(pool["entries"]), 1)
            entry = pool["entries"][0]
            self.assertEqual(set(entry), {"type", "name", "functions"})
            self.assertEqual(entry["type"], "item")
            self.assertEqual(entry["functions"], [{"function": "set_count", "count": 1}])
            drops.append(entry["name"])
        self.assertCountEqual(drops, ["minecraft:golden_sword", "horror_kids:offhand_golden_sword"])

    def test_offhand_sword_matches_golden_sword_combat_stats(self):
        item = json.loads((ROOT / "horror_kids_bp/items/offhand_golden_sword.json").read_text())["minecraft:item"]
        self.assertEqual(item["description"]["identifier"], "horror_kids:offhand_golden_sword")
        self.assertEqual(item["description"]["menu_category"]["category"], "equipment")
        c = item["components"]
        self.assertTrue(c["minecraft:allow_off_hand"])
        self.assertTrue(c["minecraft:hand_equipped"])
        self.assertEqual(c["minecraft:max_stack_size"], 1)
        self.assertEqual(1 + c["minecraft:damage"], 4)
        self.assertEqual(c["minecraft:durability"]["max_durability"], 32)
        self.assertEqual(c["minecraft:enchantable"], {"slot": "sword", "value": 22})
        self.assertIn("minecraft:is_sword", c["minecraft:tags"]["tags"])
        self.assertIn("minecraft:golden_tier", c["minecraft:tags"]["tags"])
        repairs = c["minecraft:repairable"]["repair_items"]
        self.assertIn({"items": ["minecraft:gold_ingot"],
                       "repair_amount": "query.max_durability * 0.25"}, repairs)

    def test_packaged_resources_and_two_scaled_swords(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        for addon in MODS:
            for kind in ("bp", "rp"):
                shutil.copytree(addon.pack_dir(ROOT, kind), addon.pack_dir(root, kind))
        package(root)
        mod = MODS[1]
        def packed(addon, kind):
            with ZipFile(root / "dist" / f"{addon.package}-{addon.version(root)}.mcaddon") as outer:
                self.assertIsNone(outer.testzip())
                data = outer.read(f"{addon.package}-{kind.upper()}-{addon.version(root)}.mcpack")
            return ZipFile(BytesIO(data))
        with packed(mod, "bp") as bp, packed(mod, "rp") as rp:
            client = json.loads(rp.read("entity/light_saver.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(client["identifier"], self.entity["description"]["identifier"])
            self.assertIn("entities/light_saver.json", bp.namelist())
            packed_entity = json.loads(bp.read("entities/light_saver.json"))["minecraft:entity"]
            loot = json.loads(bp.read(packed_entity["components"]["minecraft:loot"]["table"]))
            custom_drop = next(e["name"] for p in loot["pools"] for e in p["entries"]
                               if e["name"].startswith("horror_kids:"))
            item = json.loads(bp.read("items/offhand_golden_sword.json"))["minecraft:item"]
            self.assertEqual(item["description"]["identifier"], custom_drop)
            c = item["components"]
            atlas = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
            icon = c["minecraft:icon"]["textures"]["default"]
            # Resolve to the bundled vanilla asset, with no copied artwork or
            # dependency on Kit Crafting's resource pack.
            self.assertEqual(atlas[icon]["textures"], "textures/items/gold_sword")
            self.assertIn(c["minecraft:display_name"]["value"] + "=Offhand Golden Sword",
                          rp.read("texts/en_US.lang").decode())
            self.assertEqual(float(client["scripts"]["scale"]), 0.6)
            model = json.loads(rp.read("models/entity/light_saver.geo.json"))["minecraft:geometry"][0]
            self.assertEqual(model["description"]["identifier"], client["geometry"]["default"])
            bones = {b["name"]: b for b in model["bones"]}
            for bone in bones.values():
                if "parent" in bone:
                    self.assertIn(bone["parent"], bones)
            for side in ("left", "right"):
                sword = bones[side + "_sword"]
                self.assertEqual(sword["parent"], side + "arm")
                self.assertGreaterEqual(len(sword["cubes"]), 4)
            body_cubes = [cube for name, bone in bones.items() if not name.endswith("_sword")
                          for cube in bone.get("cubes", [])]
            lowest = min(c["origin"][1] for c in body_cubes)
            highest = max(c["origin"][1] + c["size"][1] for c in body_cubes)
            self.assertAlmostEqual((highest - lowest) / 16 * 0.6,
                                   self.components["minecraft:collision_box"]["height"])
            animations = json.loads(rp.read("animations/light_saver.animation.json"))["animations"]
            for name in client["animations"].values():
                self.assertTrue(animations[name]["bones"].keys() <= bones.keys())
                self.assertIn("query.is_charging", json.dumps(animations[name]))
            controllers = json.loads(rp.read("render_controllers/light_saver.render_controllers.json"))["render_controllers"]
            self.assertTrue(set(client["render_controllers"]) <= controllers.keys())
            texture = rp.read(client["textures"]["default"] + ".png")
            self.assertEqual(texture[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual(struct.unpack(">II", texture[16:24]),
                             (model["description"]["texture_width"], model["description"]["texture_height"]))
            self.assertIn("entity.horror_kids:light_saver.name=The Light Saver", rp.read("texts/en_US.lang").decode())
        with packed(MODS[0], "bp") as bp:
            self.assertNotIn("entities/light_saver.json", bp.namelist())
            self.assertNotIn("items/offhand_golden_sword.json", bp.namelist())
            self.assertNotIn("loot_tables/entities/light_saver.json", bp.namelist())


if __name__ == "__main__":
    unittest.main()
