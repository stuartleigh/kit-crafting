"""Integration checks for independent releases, archive contents and download links."""
import hashlib
from html.parser import HTMLParser
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from packs import MODS, ROOT, bump, package, validate
from build_site import build_site
from package_hatted_guest import validate as validate_hatted_guest
from package_world_of_minecraft import verify as verify_world_of_minecraft
from kit_pop_takedown import build_takedown


class Links(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.downloads = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and "download" in attrs:
            self.downloads.append(attrs)


class PackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = TemporaryDirectory()
        cls.addClassCleanup(cls.temporary.cleanup)
        cls.root = Path(cls.temporary.name)
        for mod in MODS:
            for kind in mod.kinds:
                shutil.copytree(mod.pack_dir(ROOT, kind), mod.pack_dir(cls.root, kind))
        shutil.copytree(ROOT / "site", cls.root / "site")
        (cls.root / "artifacts").mkdir()
        shutil.copy(ROOT / "artifacts/grabaneeta-break-free.mp4", cls.root / "artifacts")
        package(cls.root)
        build_site(cls.root)

    def preserve_manifests(self):
        for mod in MODS:
            for kind in mod.kinds:
                path = mod.pack_dir(self.root, kind) / "manifest.json"
                self.addCleanup(path.write_bytes, path.read_bytes())

    def packed(self, mod, kind):
        addon = self.root / "dist" / f"{mod.package}-{mod.version(self.root)}.mcaddon"
        with ZipFile(addon) as outer:
            self.assertIsNone(outer.testzip())
            self.assertEqual(len(outer.namelist()), 2)
            data = outer.read(f"{mod.package}-{kind.upper()}-{mod.version(self.root)}.mcpack")
        return ZipFile(BytesIO(data))

    def test_downloads_match_versions_and_checksums(self):
        site = self.root / "_site"
        catalog = json.loads((site / "mods.json").read_text())
        html = (site / "index.html").read_text()
        self.assertNotIn("{{", html)
        downloads = Links(html).downloads
        links = [link for link in downloads if link["download"].endswith(".mcaddon")]
        skin_links = [link for link in downloads if link["download"].endswith(".mcpack")]
        self.assertEqual(set(catalog), {"kit-crafting", "horror-kids", "deep-down-secrets",
                                        "horror-server", "poppy-playtime-kit-version", "harry-disease",
                                        "folklore-legends", "kit-pop-demon-hunters", "world-of-minecraft",
                                        "hatted-guest", "sea-horror-kids", "sea-sea", "kit-of-kitten",
                                        "rainbow-friends", "pit-crew"})
        self.assertEqual(len(skin_links), sum(mod.has_skins for mod in MODS))
        self.assertEqual(len(downloads), len(MODS) + len(skin_links))
        self.assertEqual(len(links), len(MODS))
        for mod, link in zip(MODS, links):
            metadata_path = "version.json" if mod.id == "kit-crafting" else f"{mod.id}-version.json"
            metadata = json.loads((site / metadata_path).read_text())
            target = urlsplit(link["href"])
            self.assertEqual(target.path, metadata["file"])
            self.assertEqual(link["download"], metadata["file"])
            self.assertEqual(parse_qs(target.query)["v"], [mod.version(self.root)])
            self.assertEqual(metadata["sha256"], hashlib.sha256((site / target.path).read_bytes()).hexdigest())
            self.assertEqual(catalog[mod.id], {"name": mod.name, **metadata})
            if mod.has_skins:
                skins = metadata["skins"]
                skin_link = next(s for s in skin_links if s["download"] == skins["file"])
                target = urlsplit(skin_link["href"])
                self.assertEqual(target.path, skins["file"])
                self.assertEqual(skin_link["download"], target.path)
                self.assertEqual(parse_qs(target.query)["v"], [mod.version(self.root)])
                self.assertEqual(skins["sha256"], hashlib.sha256((site / target.path).read_bytes()).hexdigest())

    def test_pit_crew_worker_and_rig(self):
        mod = next(m for m in MODS if m.id == "pit-crew")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            actor = json.loads(bp.read("entities/copperback.json"))["minecraft:entity"]
            client = json.loads(rp.read("entity/copperback.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(actor["description"]["identifier"], client["identifier"])
            self.assertNotIn("entities/creeper.json", bp.namelist())
            self.assertEqual(actor["components"]["minecraft:inventory"]["inventory_size"], 27)
            self.assertTrue(actor["components"]["minecraft:inventory"]["restrict_to_owner"])
            self.assertTrue(actor["description"]["properties"]["pit_crew:pose"]["client_sync"])
            self.assertIn("scripts/mine.js", bp.namelist())
            self.assertIn("scripts/main.js", bp.namelist())
            self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
            model = json.loads(rp.read("models/entity/copperback.geo.json"))["minecraft:geometry"][0]
            self.assertEqual(model["description"]["identifier"], client["geometry"]["default"])
            bones = {bone["name"] for bone in model["bones"]}
            self.assertTrue({"pick", "pack", "eyes", "head"} <= bones)
            clips = json.loads(rp.read("animations/copperback.animation.json"))["animations"]
            for clip in client["animations"].values():
                self.assertTrue(set(clips[clip]["bones"]) <= bones)
            self.assertEqual(bp.read("pack_icon.png"), rp.read("pack_icon.png"))
            self.assertTrue((self.root / "_site/pit-crew.png").is_file())

    def test_rainbow_friends_eggs_and_models(self):
        for name in ("red", "green", "blue", "orange", "purple"):
            with self.subTest(mob=name):
                self.check_rainbow_friend(name)

    def check_rainbow_friend(self, name):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertEqual(bp.read("pack_icon.png"), rp.read("pack_icon.png"))
            self.assertFalse(any(p.startswith("spawn_rules/") for p in bp.namelist()))
            actor = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]["description"]
            client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(actor["identifier"], f"rainbow_friends:{name}")
            self.assertTrue(actor["is_spawnable"] and actor["is_summonable"])
            self.assertEqual(client["identifier"], actor["identifier"])
            self.assertIn("spawn_egg", client)
            self.assertIn(f"item.spawn_egg.entity.rainbow_friends:{name}.name={name.title()} Spawn Egg",
                          rp.read("texts/en_US.lang").decode())
            self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
            geo, = json.loads(rp.read(f"models/entity/{name}.geo.json"))["minecraft:geometry"]
            self.assertEqual(client["geometry"]["default"], geo["description"]["identifier"])
            for bone in geo["bones"]:
                for cube in bone["cubes"]:
                    w, h, d = cube["size"]
                    self.assertLessEqual(2 * (w + d), 64, bone["name"])
                    self.assertLessEqual(h + d, 64, bone["name"])
            bones = {bone["name"] for bone in geo["bones"]}
            clips = json.loads(rp.read(f"animations/{name}.animation.json"))["animations"]
            controllers = json.loads(rp.read(f"animation_controllers/{name}.controller.json"))["animation_controllers"]
            for key in client["animations"].values():
                if key.startswith("controller."):
                    self.assertIn(key, controllers)
                else:
                    self.assertLessEqual(set(clips[key]["bones"]), bones)

    def test_purple_vent_grab(self):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            actor = json.loads(bp.read("entities/purple.json"))["minecraft:entity"]
            self.assertIn(b"./purple.js", bp.read("scripts/main.js"))
            self.assertIn("scripts/purple.js", bp.namelist())
            client = json.loads(rp.read("entity/purple.entity.json"))["minecraft:client_entity"]["description"]
            controllers = json.loads(rp.read("animation_controllers/purple.controller.json"))["animation_controllers"]
            clips = json.loads(rp.read("animations/purple.animation.json"))["animations"]
        self.assertNotIn("minecraft:movement", actor["components"])
        props = actor["description"]["properties"]
        self.assertTrue(props["rainbow_friends:turn"]["client_sync"])
        flag = "rainbow_friends:grabbing"
        self.assertTrue(props[flag]["client_sync"])
        self.assertFalse(props[flag]["default"])
        for event, active in (("emerge", True), ("hide", False)):
            action = actor["events"]["rainbow_friends:" + event]
            self.assertEqual(action["set_property"][flag], active)
            group, = action["add"]["component_groups"]
            box = actor["component_groups"][group]["minecraft:collision_box"]
            self.assertEqual(box["height"] > 1, active)
        bindings = client["animations"]
        motion = controllers[bindings["motion"]]
        hidden = motion["states"][motion["initial_state"]]
        self.assertEqual(hidden["transitions"], [{"reaching": f"query.property('{flag}')"}])
        self.assertIn("hide", hidden["animations"])
        self.assertIn("grab", motion["states"]["reaching"]["animations"])
        grab = clips[bindings["grab"]]
        self.assertEqual(grab["animation_length"], 1.6)
        for side in ("left", "right"):
            self.assertIn("0.55", grab["bones"][side+"_arm"]["rotation"])
            self.assertIn(side+"_grate", grab["bones"])

    def test_orange_pounce_and_bite(self):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            actor = json.loads(bp.read("entities/orange.json"))["minecraft:entity"]
            self.assertNotIn("minecraft:behavior.nearest_attackable_target", actor["components"])
            self.assertNotIn("minecraft:attack", actor["components"])
            self.assertIn(b"./orange.js", bp.read("scripts/main.js"))
            self.assertIn("scripts/orange.js", bp.namelist())
            flag = actor["description"]["properties"]["rainbow_friends:pouncing"]
            self.assertFalse(flag["default"])
            self.assertTrue(flag["client_sync"])
            client = json.loads(rp.read("entity/orange.entity.json"))["minecraft:client_entity"]["description"]
            controllers = json.loads(rp.read("animation_controllers/orange.controller.json"))["animation_controllers"]
            clips = json.loads(rp.read("animations/orange.animation.json"))["animations"]
        bindings = client["animations"]
        self.assertIn("motion", client["scripts"]["animate"])
        motion = controllers[bindings["motion"]]
        states = motion["states"]
        flag_query = "query.property('rainbow_friends:pouncing')"
        self.assertEqual(states[motion["initial_state"]]["transitions"], [{"leaping": flag_query}])
        self.assertEqual(states["leaping"]["transitions"], [{"roaming": "!" + flag_query}])
        name, = states["leaping"]["animations"]
        pounce = clips[bindings[name]]
        self.assertEqual(pounce["animation_length"], 1)
        jaw = pounce["bones"]["jaw"]["rotation"]
        self.assertGreater(jaw["0.61"][0], 0)
        self.assertEqual(jaw["0.7"][0], 0)
        self.assertIn("tail5", pounce["bones"])

    def test_blue_only_targets_visible_players_who_are_not_hiding(self):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp:
            mob = json.loads(bp.read("entities/blue.json"))["minecraft:entity"]["components"]
        target = mob["minecraft:behavior.nearest_attackable_target"]
        rule, = target["entity_types"]
        self.assertTrue(target["must_see"])
        self.assertTrue(rule["reevaluate_description"])
        self.assertEqual(rule["max_dist"], mob["minecraft:follow_range"]["value"])
        self.assertCountEqual(rule["filters"]["all_of"], [
            {"test": "is_family", "subject": "other", "value": "player"},
            {"test": "is_difficulty", "operator": "!=", "value": "peaceful"},
            {"any_of": [
                {"test": "is_sneaking", "subject": "other", "value": False},
                {"test": "is_moving", "subject": "other", "value": True},
            ]},
        ])

    def test_blue_waves_and_slams_with_both_arms(self):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            mob = json.loads(bp.read("entities/blue.json"))["minecraft:entity"]["components"]
            client = json.loads(rp.read("entity/blue.entity.json"))["minecraft:client_entity"]["description"]
            controllers = json.loads(rp.read("animation_controllers/blue.controller.json"))["animation_controllers"]
            clips = json.loads(rp.read("animations/blue.animation.json"))["animations"]
            geo, = json.loads(rp.read("models/entity/blue.geo.json"))["minecraft:geometry"]

        bones = {bone["name"] for bone in geo["bones"]}
        self.assertLessEqual({"eye", "button", "crown", "drip"}, bones)
        self.assertIn("motion", client["scripts"]["animate"])
        bindings = client["animations"]
        motion = controllers[bindings["motion"]]
        states = motion["states"]
        self.assertIn("wave", states[motion["initial_state"]]["animations"])
        self.assertIn("left_forearm", clips[bindings["wave"]]["bones"])
        for state in ("resting", "moving"):
            self.assertIn({"attacking": "query.is_delayed_attacking"}, states[state]["transitions"])
        self.assertEqual(states["attacking"]["transitions"], [{"resting": "!query.is_delayed_attacking"}])
        action, = states["attacking"]["animations"]
        slam = clips[bindings[action]]
        # One health point is half a heart. Check the unarmoured Normal hit.
        damage = mob["minecraft:attack"]["damage"]
        self.assertEqual(20 - damage, 1)
        self.assertEqual(19 - damage, 0)
        attack = mob["minecraft:behavior.delayed_attack"]
        self.assertEqual(attack["attack_duration"], slam["animation_length"])
        hit = str(attack["attack_duration"] * attack["hit_delay_pct"])
        for arm in ("left_arm", "right_arm"):
            rotation = slam["bones"][arm]["rotation"]
            self.assertLess(rotation["0.5"][0], rotation[hit][0])
            self.assertEqual(rotation["1.2"], [0, 0, 0])

    def test_green_roams_without_sight_and_syncs_grip(self):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            script, = [m for m in json.loads(bp.read("manifest.json"))["modules"] if m["type"] == "script"]
            self.assertIn(b"./green.js", bp.read(script["entry"]))
            self.assertIn("scripts/green.js", bp.namelist())
            actor = json.loads(bp.read("entities/green.json"))["minecraft:entity"]
            components = actor["components"]
            self.assertIn("minecraft:behavior.random_stroll", components)
            self.assertNotIn("minecraft:behavior.nearest_attackable_target", components)
            self.assertNotIn("minecraft:behavior.look_at_player", components)
            reach = actor["description"]["properties"]["rainbow_friends:reach"]
            self.assertTrue(reach["client_sync"])
            self.assertEqual(reach["range"], [0, 2])
            self.assertIn(b"query.property('rainbow_friends:reach')", rp.read("entity/green.entity.json"))
            clips = json.loads(rp.read("animations/green.animation.json"))["animations"]
            grab = clips["animation.rainbow_friends.green.grab"]
            self.assertEqual(grab["animation_length"], 1.25)
            for side in ("left", "right"):
                self.assertIn("0.7", grab["bones"][side+"_hand"]["rotation"])

    def test_red_chases_visible_players_and_punches(self):
        mod = next(m for m in MODS if m.id == "rainbow-friends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            mob = json.loads(bp.read("entities/red.json"))["minecraft:entity"]["components"]
            client = json.loads(rp.read("entity/red.entity.json"))["minecraft:client_entity"]["description"]
            clips = json.loads(rp.read("animations/red.animation.json"))["animations"]
            controllers = json.loads(rp.read("animation_controllers/red.controller.json"))["animation_controllers"]

        target = mob["minecraft:behavior.nearest_attackable_target"]
        self.assertTrue(target["must_see"])
        rule, = target["entity_types"]
        self.assertEqual(rule["max_dist"], 16)
        self.assertCountEqual(rule["filters"]["all_of"], [
            {"test": "is_family", "subject": "other", "value": "player"},
            {"test": "is_difficulty", "operator": "!=", "value": "peaceful"},
        ])
        attack = mob["minecraft:behavior.delayed_attack"]
        self.assertTrue(attack["track_target"])
        self.assertGreater(mob["minecraft:movement"]["value"] * attack["speed_multiplier"], 0)
        self.assertEqual(mob["minecraft:attack"]["damage"], 4)
        self.assertIn("combat", client["scripts"]["animate"])
        controller = controllers[client["animations"]["combat"]]
        states = controller["states"]
        ready = controller["initial_state"]
        self.assertEqual(states[ready]["transitions"], [{"punch": "query.is_delayed_attacking"}])
        self.assertEqual(states["punch"]["transitions"], [{ready: "!query.is_delayed_attacking"}])
        clip, = states["punch"]["animations"]
        strike = clips[client["animations"][clip]]
        self.assertEqual(strike["animation_length"], attack["attack_duration"])
        hit = str(attack["attack_duration"] * attack["hit_delay_pct"])
        self.assertLess(strike["bones"]["right_arm"]["rotation"][hit][0], -90)

    def test_kit_of_kitten_release(self):
        mod = next(m for m in MODS if m.id == "kit-of-kitten")
        self.assertEqual(mod.tag(self.root), "kit-of-kitten-v" + mod.version(self.root))
        site = self.root / "_site"
        self.assertIn('id="kit-of-kitten"', (site / "index.html").read_text())
        self.assertEqual((site / "kit-of-kitten.png").read_bytes(), (self.root / "site/kit-of-kitten.png").read_bytes())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertEqual(bp.read("pack_icon.png"), rp.read("pack_icon.png"))
            self.assertTrue(bp.read("pack_icon.png").startswith(b"\x89PNG"))

    def test_jumbo_josh_egg_and_combat(self):
        self.check_kit_of_kitten_mob("jumbo_josh", "Jumbo Josh", 40, 5,
                                     {"hook": "right_arm", "slam": "right_arm"})

    def test_hijacked_banban_egg_and_combat(self):
        self.check_kit_of_kitten_mob("hijacked_banban", "Hijacked BanBan", 30, 2,
                                     {"lash": "tongue", "swipe": "left_hand"})

    def test_zolfius_egg_and_combat(self):
        self.check_kit_of_kitten_mob("zolfius", "Zolfius", 40, 20,
                                     {"dive": "head", "sweep": "head"}, movement="hover")

    def test_zolfius_drifts_low_without_walking(self):
        mod = next(m for m in MODS if m.id == "kit-of-kitten")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            components = json.loads(bp.read("entities/zolfius.json"))["minecraft:entity"]["components"]
            client = json.loads(rp.read("entity/zolfius.entity.json"))["minecraft:client_entity"]["description"]
            clips = json.loads(rp.read("animations/zolfius.animation.json"))["animations"]

        self.assertFalse(components["minecraft:physics"]["has_gravity"])
        self.assertIn("minecraft:can_fly", components)
        self.assertIn("minecraft:movement.hover", components)
        self.assertTrue(components["minecraft:navigation.hover"]["can_path_from_air"])
        self.assertTrue(0 < components["minecraft:flying_speed"]["value"] <= 0.1)
        hover = components["minecraft:behavior.random_hover"]
        self.assertGreater(hover["xz_dist"], 0)
        self.assertLessEqual(hover["hover_height"][1], 1)
        self.assertGreater(hover["priority"], components["minecraft:behavior.delayed_attack"]["priority"])
        for key in ("navigation.walk", "movement.basic", "behavior.random_stroll", "jump.static"):
            self.assertNotIn("minecraft:" + key, components)
        self.assertIn("hover", client["scripts"]["animate"])
        bob = clips[client["animations"]["hover"]]
        self.assertTrue(bob["loop"])
        self.assertIn("query.life_time", bob["bones"]["base"]["position"][1])

    def check_kit_of_kitten_mob(self, mob, label, health, damage, attacks, movement="walk"):
        mod = next(m for m in MODS if m.id == "kit-of-kitten")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertFalse(any(p.startswith(("spawn_rules/", "scripts/")) for p in bp.namelist()))
            actor = json.loads(bp.read(f"entities/{mob}.json"))["minecraft:entity"]
            client = json.loads(rp.read(f"entity/{mob}.entity.json"))["minecraft:client_entity"]["description"]
            identifier = f"kit_of_kitten:{mob}"
            self.assertEqual(actor["description"]["identifier"], identifier)
            self.assertTrue(actor["description"]["is_spawnable"])
            self.assertTrue(actor["description"]["is_summonable"])
            self.assertEqual(client["identifier"], identifier)
            self.assertIn("spawn_egg", client)
            self.assertIn(f"item.spawn_egg.entity.{identifier}.name={label} Spawn Egg",
                          rp.read("texts/en_US.lang").decode())
            self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
            geo, = json.loads(rp.read(f"models/entity/{mob}.geo.json"))["minecraft:geometry"]
            self.assertEqual(geo["description"]["identifier"], client["geometry"]["default"])
            clips = json.loads(rp.read(f"animations/{mob}.animation.json"))["animations"]
            controllers = json.loads(rp.read(f"animation_controllers/{mob}.json"))["animation_controllers"]

        components = actor["components"]
        self.assertEqual(components["minecraft:health"], {"value": health, "max": health})
        self.assertEqual(components["minecraft:attack"]["damage"], damage)
        attack = components["minecraft:behavior.delayed_attack"]
        speed = components["minecraft:movement"]["value"] * attack["speed_multiplier"]
        self.assertTrue(0 < speed < 0.2)
        hit = str(attack["attack_duration"] * attack["hit_delay_pct"])
        bindings = client["animations"]
        self.assertIn("combat", client["scripts"]["animate"])
        controller = controllers[bindings["combat"]]
        states = controller["states"]
        ready = controller["initial_state"]
        bones = {b["name"] for b in geo["bones"]}
        for name in ("idle", movement, *attacks):
            clip = clips[bindings[name]]
            self.assertLessEqual(set(clip["bones"]), bones)
            if name in attacks:
                self.assertEqual(states[ready]["transitions"], [{name: "query.is_delayed_attacking"}])
                self.assertEqual(states[name]["animations"], [name])
                self.assertEqual(clip["animation_length"], attack["attack_duration"])
                self.assertIn(hit, clip["bones"][attacks[name]]["rotation"])
                ready, = states[name]["transitions"][0]
                self.assertEqual(states[name]["transitions"][0][ready], "!query.is_delayed_attacking")
        self.assertEqual(ready, controller["initial_state"])

    def test_kit_of_kitten_targets(self):
        mod = next(m for m in MODS if m.id == "kit-of-kitten")
        with self.packed(mod, "bp") as bp:
            mobs = [json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]["components"]
                    for name in ("jumbo_josh", "hijacked_banban", "zolfius")]
        nearest = "minecraft:behavior.nearest_attackable_target"
        for mob in mobs:
            self.assertEqual(mobs[0][nearest], mob[nearest])
            self.assertNotIn("minecraft:behavior.hurt_by_target", mob)
        rule, = mobs[0][nearest]["entity_types"]

        def targets(families, difficulty="normal", other_components=()):
            def matches(node):
                if "all_of" in node:
                    return all(map(matches, node["all_of"]))
                if "any_of" in node:
                    return any(map(matches, node["any_of"]))
                if "none_of" in node:
                    return not any(map(matches, node["none_of"]))
                if node["test"] == "is_difficulty":
                    match = difficulty == node["value"]
                else:
                    self.assertEqual(node["subject"], "other")
                    values = {"is_family": families, "has_component": other_components}
                    match = node["value"] in values[node["test"]]
                return not match if node.get("operator") == "!=" else match
            return matches(rule["filters"])

        for tags in ("player", "cow mob", "villager mob", "wolf mob", "irongolem mob", "goat animal",
                     "panda", "fish aquatic", "enderman monster mob", "piglin monster mob",
                     "zombie_pigman undead monster mob", "zombie_nautilus aquatic monster mob"):
            self.assertTrue(targets(tags.split()), tags)
        for tags in ("zombie monster mob", "creeper monster mob", "piglin piglin_brute monster",
                     "dragon mob", "hoglin mob", "armor_stand inanimate mob", "npc mob", "seasea_enemy mob"):
            self.assertFalse(targets(tags.split()), tags)
        for mob in mobs:
            self.assertFalse(targets(mob["minecraft:type_family"]["family"]))
        self.assertFalse(targets(["poppy_playtime_kit", "mob"], other_components=[nearest]))
        self.assertFalse(targets(["player"], difficulty="peaceful"))

    def test_sea_sea_boss_assets_and_diver(self):
        mod = next(m for m in MODS if m.id == "sea-sea")
        self.assertEqual(mod.tag(self.root), "sea-sea-v" + mod.version(self.root))
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            atlas = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
            clips = json.loads(rp.read("animations/seasea.animation.json"))["animations"]
            bosses = ("grabalita", "swaptopus", "borbalimpa", "shampafymalimpa", "follomanta")
            enemies = ("puffer", "jelly", "snapper", "eel", "crab", "angler")
            self.assertEqual(len(clips), len(bosses + enemies))
            self.assertTrue(rp.read("sounds/seasea/pop.ogg").startswith(b"OggS"))
            labels = rp.read("texts/en_US.lang").decode()
            for name in bosses + enemies:
                entity = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
                client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
                self.assertEqual(entity["description"]["identifier"], client["identifier"])
                if name in bosses:
                    loot = json.loads(bp.read(entity["components"]["minecraft:loot"]["table"]))
                    self.assertEqual(loot["pools"][0]["entries"][0]["name"], f"seasea:{name}_core")
                else:
                    self.assertTrue(entity["description"]["is_spawnable"])
                    self.assertIn("spawn_egg", client)
                    self.assertIn(f"item.spawn_egg.entity.seasea:{name}.name=", labels)
                    self.assertIn("seasea_enemy", entity["components"]["minecraft:type_family"]["family"])
                    self.assertNotIn("minecraft:boss", entity["components"])
                    self.assertNotIn("minecraft:loot", entity["components"])
                self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
                geo = json.loads(rp.read(f"models/entity/{name}.geo.json"))["minecraft:geometry"][0]
                self.assertEqual(geo["description"]["identifier"], client["geometry"]["default"])
                bones = {b["name"] for b in geo["bones"]}
                self.assertLessEqual(set(clips[client["animations"]["swim"]]["bones"]), bones)
            self.assertEqual(len(atlas), 7)
            for key, entry in atlas.items():
                self.assertIn(entry["textures"] + ".png", rp.namelist())
                item = json.loads(bp.read("items/" + key.removeprefix("seasea_") + ".json"))["minecraft:item"]
                self.assertEqual(item["components"]["minecraft:icon"]["textures"]["default"], key)
            for fx in ("bubble", "lava", "kelp", "chain", "star", "pearl"):
                desc = json.loads(rp.read(f"particles/{fx}.particle.json"))["particle_effect"]["description"]
                self.assertIn(desc["basic_render_parameters"]["texture"] + ".png", rp.namelist())
        with ZipFile(self.root / "_site/Sea-Sea-SKINS.mcpack") as skins:
            self.assertIsNone(skins.testzip())
            skin, = json.loads(skins.read("skins.json"))["skins"]
            self.assertEqual(skin["geometry"], "geometry.humanoid.custom")
            self.assertEqual(skins.read(skin["texture"])[16:24], (64).to_bytes(4, "big") * 2)

    def test_sea_horror_kids_release(self):
        mod = next(m for m in MODS if m.id == "sea-horror-kids")
        self.assertEqual(mod.tag(self.root), "sea-horror-kids-v" + mod.version(self.root))
        self.assertTrue((self.root / "_site/sea-horror-kids.png").is_file())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            icon = bp.read("pack_icon.png")
            self.assertEqual(icon, rp.read("pack_icon.png"))
            self.assertEqual(icon[16:24], (256).to_bytes(4, "big") * 2)
            entity = json.loads(bp.read("entities/el_gran_maja.json"))["minecraft:entity"]
            desc = entity["description"]
            self.assertTrue(desc["is_spawnable"] and desc["is_summonable"])
            self.assertFalse(any(p.startswith("spawn_rules/") for p in bp.namelist()))
            client = json.loads(rp.read("entity/el_gran_maja.entity.json"))["minecraft:client_entity"]["description"]
            ident = "sea_horror_kids:el_gran_maja"
            self.assertEqual(desc["identifier"], ident)
            self.assertEqual(client["identifier"], ident)
            self.assertIn("spawn_egg", client)
            self.assertIn(f"item.spawn_egg.entity.{ident}.name=Spawn El Gran Maja",
                          rp.read("texts/en_US.lang").decode().splitlines())
            geo, = json.loads(rp.read("models/entity/el_gran_maja.geo.json"))["minecraft:geometry"]
            self.assertEqual(geo["description"]["identifier"], client["geometry"]["default"])
            texture = rp.read(client["textures"]["default"] + ".png")
            for key, offset in [("texture_width", 16), ("texture_height", 20)]:
                self.assertEqual(geo["description"][key], int.from_bytes(texture[offset:offset+4], "big"))
            clips = json.loads(rp.read("animations/el_gran_maja.animation.json"))["animations"]
            bones = {b["name"] for b in geo["bones"]}
            for clip in client["animations"].values():
                self.assertLessEqual(set(clips[clip]["bones"]), bones)
            self.assertIn({"bite": "query.is_delayed_attacking"}, client["scripts"]["animate"])
            bite = clips[client["animations"]["bite"]]
            swim = entity["component_groups"]["sea_horror_kids:swimming"]
            attack = swim["minecraft:behavior.delayed_attack"]
            self.assertEqual(bite["animation_length"], attack["attack_duration"])
            hit = attack["attack_duration"] * attack["hit_delay_pct"]
            jaw = bite["bones"]["jaw"]["rotation"]
            self.assertEqual(float(min(jaw, key=lambda t: jaw[t][0])), hit)
            components = entity["components"]
            self.assertEqual(components["minecraft:health"]["max"], 200)
            self.assertEqual(components["minecraft:attack"]["damage"], 10)
            loot = json.loads(bp.read(components["minecraft:loot"]["table"]))
            self.assertEqual(loot["pools"][0]["entries"][0]["name"], "minecraft:heart_of_the_sea")

    def test_grabaneeta_model_and_chains(self):
        mod = next(m for m in MODS if m.id == "sea-horror-kids")
        name = "grabaneeta_fabaneeta"
        ident = f"sea_horror_kids:{name}"
        self.assertTrue((self.root / "_site/grabaneeta-fabaneeta.png").is_file())
        preview = "grabaneeta-break-free.mp4"
        self.assertIn(f'src="{preview}?v={mod.version(self.root)}"', (self.root / "_site/index.html").read_text())
        self.assertEqual((self.root / "_site" / preview).read_bytes(), (ROOT / "artifacts" / preview).read_bytes())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            manifest = json.loads(bp.read("manifest.json"))
            script, = [m for m in manifest["modules"] if m["type"] == "script"]
            self.assertIn(b'from "./chains.js"', bp.read(script["entry"]))
            chains = bp.read("scripts/chains.js").decode()
            self.assertIn(ident, chains)
            mob = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
            desc = mob["description"]
            self.assertEqual(desc["identifier"], ident)
            self.assertTrue(desc["is_spawnable"] and desc["is_summonable"])
            self.assertNotIn("minecraft:attack", mob["components"])
            self.assertTrue(desc["properties"]["sea_horror_kids:motion"]["client_sync"])
            client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(client["identifier"], ident)
            self.assertIn("spawn_egg", client)
            self.assertIn(f"item.spawn_egg.entity.{ident}.name=Spawn Grabaneeta Fabaneeta",
                          rp.read("texts/en_US.lang").decode().splitlines())
            self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
            geo, = json.loads(rp.read(f"models/entity/{name}.geo.json"))["minecraft:geometry"]
            self.assertEqual(geo["description"]["identifier"], client["geometry"]["default"])
            bones = {bone["name"] for bone in geo["bones"]}
            self.assertFalse({"jaw", "mouth"} & bones)
            clips = json.loads(rp.read(f"animations/{name}.animation.json"))["animations"]
            rig = clips[client["animations"]["swim"]]["bones"]
            self.assertLessEqual({"head", "left_fin", "right_fin", "tail"}, set(rig))
            self.assertLessEqual(set(rig), bones)
            link = json.loads(rp.read("particles/red_link.particle.json"))["particle_effect"]["description"]
            self.assertIn(link["identifier"], chains)
            self.assertIn(link["basic_render_parameters"]["texture"] + ".png", rp.namelist())

    def test_el_gran_maja_only_hunts_swimmers(self):
        mod = next(m for m in MODS if m.id == "sea-horror-kids")
        with self.packed(mod, "bp") as bp:
            entity = json.loads(bp.read("entities/el_gran_maja.json"))["minecraft:entity"]
        events = entity["events"]
        state, = events["minecraft:entity_spawned"]["add"]["component_groups"]
        for wet in (False, True, False, True):
            active = {**entity["components"], **entity["component_groups"][state]}
            self.assertEqual(active["minecraft:physics"]["has_gravity"], not wet)
            self.assertEqual("minecraft:behavior.delayed_attack" in active, wet)
            if wet:
                hunt = active["minecraft:behavior.nearest_attackable_target"]
                target, = hunt["entity_types"]
                self.assertTrue(hunt["must_see"])
                self.assertEqual(target["max_dist"], 32)
                self.assertEqual(active["minecraft:follow_range"]["value"], 32)
                self.assertTrue(active["minecraft:behavior.delayed_attack"]["track_target"])
                self.assertTrue(target["reevaluate_description"])
                filters = target["filters"]["all_of"]
                self.assertIn({"test": "in_water", "subject": "other", "value": True}, filters)
                self.assertIn({"test": "is_family", "subject": "other", "value": "player"}, filters)
                self.assertIn({"test": "is_difficulty", "operator": "!=", "value": "peaceful"}, filters)
            trigger, = active["minecraft:environment_sensor"]["triggers"]
            self.assertEqual(trigger["filters"], {"test": "in_water", "value": not wet})
            change = events[trigger["event"]]
            self.assertEqual(change["remove"]["component_groups"], [state])
            state, = change["add"]["component_groups"]

    def test_hatted_guest_release(self):
        mod = next(m for m in MODS if m.id == "hatted-guest")
        self.assertEqual(mod.tag(self.root), "hatted-guest-v" + mod.version(self.root))
        self.assertTrue((self.root / "_site/hatted-guest.png").is_file())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            validate_hatted_guest(bp, rp)
            self.assertIn("SOUND-CREDITS.md", rp.namelist())

    def test_world_of_minecraft_release(self):
        mod = next(m for m in MODS if m.id == "world-of-minecraft")
        self.assertEqual(mod.tag(self.root), "world-of-minecraft-v" + mod.version(self.root))
        self.assertTrue((self.root / "_site/world-of-minecraft.png").is_file())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            verify_world_of_minecraft(bp, rp)

    def test_takedown_edition_replaces_only_the_local_disc(self):
        # Exercise the release packaging without needing a private MP3 or audio libraries in CI.
        def encode(source, destination):
            destination.write_bytes(source.read_bytes())
            return 182.5

        with TemporaryDirectory() as tmp, patch("kit_pop_takedown.encode", encode):
            source = Path(tmp) / "track.mp3"
            source.write_bytes(b"private song")
            addon = build_takedown(source, self.root)
        mod = next(m for m in MODS if m.id == "kit-pop-demon-hunters")
        self.assertEqual(addon.name, f"{mod.package}-Takedown-{mod.version(self.root)}.mcaddon")
        with ZipFile(addon) as outer:
            for kind in ("bp", "rp"):
                name = f"{mod.package}-{kind.upper()}-{mod.version(self.root)}.mcpack"
                with ZipFile(BytesIO(outer.read(name))) as local, self.packed(mod, kind) as standard:
                    self.assertEqual(local.namelist(), standard.namelist())
                    changes = {path for path in local.namelist() if local.read(path) != standard.read(path)}
                    if kind == "bp":
                        self.assertEqual(changes, {"items/encore.json"})
                        disc = json.loads(local.read("items/encore.json"))["minecraft:item"]
                        self.assertEqual(disc["description"]["identifier"], "kitpop:encore")
                        self.assertEqual(disc["components"]["minecraft:record"]["duration"], 182.5)
                    else:
                        self.assertEqual(changes, {"texts/en_US.lang", "sounds/kitpop/encore.ogg"})
                        self.assertEqual(local.read("sounds/kitpop/encore.ogg"), b"private song")
                        self.assertIn(b"Music Disc - Takedown", local.read("texts/en_US.lang"))
                        self.assertEqual(local.read("texts/en_US.lang").count(b"HUNTR/X - Takedown"), 2)

    def test_kit_pop_native_egg_grants_and_creative_inventory(self):
        mod = next(m for m in MODS if m.id == "kit-pop-demon-hunters")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertIn(b"function kitpop_eggs", bp.read("functions/kitpop.mcfunction").splitlines())
            command = bp.read("functions/kitpop_eggs.mcfunction").decode().strip()
            self.assertEqual(command, 'loot give @s loot "kitpop/eggs"')
            pools = json.loads(bp.read("loot_tables/kitpop/eggs.json"))["pools"]
            grants = {}
            for pool in pools:
                self.assertEqual(pool["rolls"], 1)
                entry, = pool["entries"]
                self.assertEqual(entry["name"], "minecraft:spawn_egg")
                actions = {a["function"]: a for a in entry["functions"]}
                grants[actions["set_actor_id"]["id"]] = actions["set_count"]["count"]
            self.assertEqual(grants, {"kitpop:hollow_conductor": 1, "kitpop:demon": 24})
            mobs = [json.loads(bp.read(path))["minecraft:entity"]["description"]
                    for path in bp.namelist() if path.startswith("entities/")]
            self.assertEqual({m["identifier"] for m in mobs if m["is_spawnable"]}, set(grants))
            textures = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
            labels = dict(line.split("=", 1) for line in rp.read("texts/en_US.lang").decode().splitlines())
            icons = set()
            for target in grants:
                name = target.split(":")[1]
                client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
                self.assertEqual(target, client["identifier"])
                self.assertEqual(labels[f"item.spawn_egg.entity.{target}.name"],
                                 labels[f"entity.{target}.name"] + " Spawn Egg (Kit-Pop)")
                icons.add(rp.read(textures[client["spawn_egg"]["texture"]]["textures"] + ".png"))
            self.assertEqual(len(icons), 2)
            # Existing stacks remain registered, but they must not duplicate the native eggs.
            for name in ("feedback", "static", "bass_drop", "gwi_ma"):
                item = json.loads(bp.read(f"items/{name}_egg.json"))["minecraft:item"]
                self.assertEqual(item["description"]["menu_category"]["category"], "none")
                self.assertEqual(item["description"]["identifier"], f"kitpop:{name}_egg")
                target = item["components"]["minecraft:entity_placer"]["entity"]
                self.assertEqual(target, "kitpop:hollow_conductor" if name == "gwi_ma"
                                 else "kitpop:demon<minecraft:entity_spawned>")

    def test_kit_pop_demon_egg_turns_into_exactly_one_random_demon(self):
        mod = next(m for m in MODS if m.id == "kit-pop-demon-hunters")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            demon = json.loads(bp.read("entities/demon.json"))["minecraft:entity"]
            branches = demon["events"]["minecraft:entity_spawned"]["randomize"]
            self.assertEqual([b["weight"] for b in branches], [1, 1, 1])
            targets = []
            for branch in branches:
                group, = branch["add"]["component_groups"]
                transform = demon["component_groups"][group]["minecraft:transformation"]
                self.assertEqual(transform["delay"], 0)
                target = transform["into"]
                targets.append(target)
                name = target.split(":")[1]
                mob = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
                self.assertEqual(mob["description"]["identifier"], target)
                self.assertTrue(mob["description"]["is_summonable"])
                self.assertNotIn("minecraft:transformation", mob["components"])
                client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
                self.assertNotIn("spawn_egg", client)
            self.assertCountEqual(targets, ["kitpop:feedback", "kitpop:static", "kitpop:bass_drop"])

    def test_kit_pop_native_throwing_star(self):
        mod = next(m for m in MODS if m.id == "kit-pop-demon-hunters")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            item = json.loads(bp.read("items/star_knives.json"))["minecraft:item"]["components"]
            self.assertTrue(item["minecraft:throwable"]["do_swing_animation"])
            self.assertEqual(item["minecraft:cooldown"]["duration"], 0.5)
            self.assertEqual(item["minecraft:max_stack_size"], 1)
            self.assertNotIn("kitpop:throw", item)
            star = json.loads(bp.read("entities/throwing_star.json"))["minecraft:entity"]
            client = json.loads(rp.read("entity/throwing_star.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(item["minecraft:projectile"]["projectile_entity"], star["description"]["identifier"])
            self.assertEqual(client["identifier"], star["description"]["identifier"])
            self.assertFalse(star["description"]["is_spawnable"])
            self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
            clips = json.loads(rp.read("animations/throwing_star.animation.json"))["animations"]
            self.assertIn(client["animations"]["spin"], clips)
            projectile = star["components"]["minecraft:projectile"]
            self.assertEqual(projectile["on_hit"]["impact_damage"], {"damage": 7, "filter": "monster"})
            self.assertIn("remove_on_hit", projectile["on_hit"])
            timer = star["components"]["minecraft:timer"]
            self.assertAlmostEqual(timer["time"] * 20 * projectile["power"], 18)
            event = star["events"][timer["time_down_event"]["event"]]
            group, = event["add"]["component_groups"]
            self.assertIn("minecraft:instant_despawn", star["component_groups"][group])

    def test_kit_pop_disc_weapons_and_encounters(self):
        mod = next(mod for mod in MODS if mod.id == "kit-pop-demon-hunters")
        self.assertEqual(mod.tag(self.root), "kit-pop-demon-hunters-v" + mod.version(self.root))
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertEqual(bp.read("pack_icon.png"), rp.read("pack_icon.png"))
            script = next(m for m in json.loads(bp.read("manifest.json"))["modules"] if m["type"] == "script")
            self.assertIn('from "./hunters.js"', bp.read(script["entry"]).decode())
            self.assertIn("scripts/hunters.js", bp.namelist())
            labels = rp.read("texts/en_US.lang").decode()
            items = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
            kit = bp.read("functions/kitpop.mcfunction").decode().splitlines()
            self.assertIn("give @s minecraft:jukebox", kit)
            weapons = {"star_knives": "Zoey's Throwing Knives", "prism_sword": "Rumi's Sword",
                       "comet_glaive": "Mira's Glaive"}
            for name in (*weapons, "encore"):
                item = json.loads(bp.read(f"items/{name}.json"))["minecraft:item"]
                ident = "kitpop:" + name
                self.assertEqual(item["description"]["identifier"], ident)
                self.assertIn(f"give @s {ident}", kit)
                recipe = json.loads(bp.read(f"recipes/{name}.json"))["minecraft:recipe_shaped"]
                self.assertEqual(recipe["result"]["item"], ident)
                self.assertEqual(set("".join(recipe["pattern"])) - {" "}, set(recipe["key"]))
                components = item["components"]
                self.assertIn(components["minecraft:display_name"]["value"] + "=", labels)
                texture = items[components["minecraft:icon"]["textures"]["default"]]["textures"]
                self.assertIn(texture + ".png", rp.namelist())
                if name in weapons:
                    label = components["minecraft:display_name"]["value"]
                    self.assertIn(f"{label}={weapons[name]}", labels.splitlines())
                    self.assertEqual(texture, f"textures/items/kitpop/{name}")
                    png = rp.read(texture + ".png")
                    self.assertEqual(png[16:24], (64).to_bytes(4, "big") * 2)
                    self.assertEqual(png[25], 6)  # RGBA
                    self.assertTrue(components["minecraft:hand_equipped"])
                    self.assertGreater(components["minecraft:damage"], 1)

            record = json.loads(bp.read("items/encore.json"))["minecraft:item"]["components"]["minecraft:record"]
            events = json.loads(rp.read("sounds.json"))["individual_event_sounds"]["events"]
            sound = events[record["sound_event"]]["sound"]
            definitions = json.loads(rp.read("sounds/sound_definitions.json"))["sound_definitions"]
            self.assertEqual(definitions[sound]["category"], "record")
            entities = json.loads(rp.read("sounds.json"))["entity_sounds"]["entities"]
            for mob in entities.values():
                for cue in mob["events"].values():
                    if cue.startswith("kitpop."):
                        path, = definitions[cue]["sounds"]
                        self.assertTrue(rp.read(path + ".ogg").startswith(b"OggS"))
            audio = rp.read(definitions[sound]["sounds"][0]["name"] + ".ogg")
            # Vorbis identification header, then the final Ogg page's sample count.
            self.assertEqual(audio[28:35], b"\x01vorbis")
            rate = int.from_bytes(audio[40:44], "little")
            end = audio.rindex(b"OggS")
            frames = int.from_bytes(audio[end+6:end+14], "little")
            self.assertEqual(frames / rate, record["duration"])
            self.assertEqual(record["duration"], 48)

            clips = json.loads(rp.read("animations/kitpop.animation.json"))["animations"]
            clips.update(json.loads(rp.read("animations/gwi_ma.animation.json"))["animations"])
            for name in ("static", "bass_drop", "feedback", "hollow_conductor"):
                mob = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
                client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
                self.assertEqual(mob["description"]["identifier"], client["identifier"])
                self.assertTrue(mob["description"]["is_summonable"])
                self.assertEqual(mob["description"]["spawn_category"], "monster")
                self.assertNotIn("minecraft:pushable", mob["components"])
                for key in ("minecraft:pushable_by_entity", "minecraft:pushable_by_block"):
                    self.assertEqual(key in mob["components"], name != "hollow_conductor")
                self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
                model, = json.loads(rp.read(f"models/entity/kitpop/{name}.geo.json"))["minecraft:geometry"]
                self.assertEqual(client["geometry"]["default"], model["description"]["identifier"])
                bones = {bone["name"] for bone in model["bones"]}
                for clip in client["animations"].values():
                    self.assertLessEqual(set(clips[clip]["bones"]), bones)
                comp = mob["components"]
                self.assertIn("kitpop_demon", comp["minecraft:type_family"]["family"])
                desc = model["description"]
                atlas = rp.read(client["textures"]["default"] + ".png")
                width, height = desc["texture_width"], desc["texture_height"]
                self.assertEqual(atlas[16:24], width.to_bytes(4, "big") + height.to_bytes(4, "big"))
                for bone in model["bones"]:
                    if "parent" in bone:
                        self.assertIn(bone["parent"], bones)
                    for cube in bone["cubes"]:
                        self.assertTrue(all(n > 0 for n in cube["size"]))
                        for face in cube["uv"].values():
                            u, v = face["uv"]
                            w, h = face["uv_size"]
                            self.assertTrue(0 <= u < u+w <= width and 0 <= v < v+h <= height)
                if name == "hollow_conductor":
                    self.assertEqual(comp["minecraft:boss"]["name"], "Gwi-ma")
                    self.assertEqual(comp["minecraft:health"]["max"], 180)
                    self.assertIn("entity.kitpop:hollow_conductor.name=Gwi-ma", labels.splitlines())
                    self.assertEqual(bp.read("functions/gwi_ma.mcfunction").decode().strip(),
                                     "summon kitpop:hollow_conductor ~ ~ ~8")
                    self.assertEqual(client["materials"]["default"], "entity_emissive")
                    self.assertIn({"bite": "query.is_delayed_attacking"}, client["scripts"]["animate"])
                    attack = comp["minecraft:behavior.delayed_attack"]
                    bite = clips[client["animations"]["bite"]]
                    self.assertEqual(bite["animation_length"], attack["attack_duration"])
                    impact = attack["attack_duration"] * attack["hit_delay_pct"]
                    for jaw in ("upper_jaw", "lower_jaw"):
                        keys = bite["bones"][jaw]["position"]
                        self.assertNotEqual(keys["0.62"][1], 0)
                        self.assertEqual(keys[f"{impact:.2f}"], [0, 0, 0])
                    choice, = comp["minecraft:behavior.summon_entity"]["summon_choices"]
                    self.assertEqual(choice["sequence"][0]["entity_type"], "kitpop:feedback")
                    self.assertNotIn(f"spawn_rules/{name}.json", bp.namelist())
                else:
                    self.assertEqual(comp["minecraft:health"]["max"], 1)
                    self.assertEqual(client["materials"]["default"], "entity_emissive")
                    self.assertIn("hair", bones)
                    sticks = {bone["name"]: bone["parent"] for bone in model["bones"]
                              if bone["name"].endswith("_lightstick")}
                    expected = {"feedback": {"left", "right"}, "static": {"left"}, "bass_drop": set()}
                    self.assertEqual(sticks, {side + "_lightstick": side + "_arm" for side in expected[name]})
                    if sticks:
                        self.assertIn("cheer", client["scripts"]["animate"])
                        self.assertLessEqual(set(sticks), set(clips[client["animations"]["cheer"]]["bones"]))
                    rule = json.loads(bp.read(f"spawn_rules/{name}.json"))["minecraft:spawn_rules"]
                    self.assertEqual(rule["description"]["identifier"], client["identifier"])
                    self.assertGreaterEqual(rule["conditions"][0]["minecraft:herd"]["min_size"], 3)

    def test_kit_pop_skin_download_and_version_bump(self):
        mod = next(mod for mod in MODS if mod.id == "kit-pop-demon-hunters")
        with ZipFile(self.root / "_site" / f"{mod.package}-SKINS.mcpack") as pack:
            self.assertIsNone(pack.testzip())
            icon = pack.read("pack_icon.png")
            self.assertEqual(icon[16:24], (256).to_bytes(4, "big") * 2)
            with self.packed(mod, "rp") as rp:
                self.assertEqual(icon, rp.read("pack_icon.png"))
            self.assertEqual(json.loads(pack.read("manifest.json"))["modules"][0]["type"], "skin_pack")
            skins = json.loads(pack.read("skins.json"))["skins"]
            labels = pack.read("texts/en_US.lang").decode()
            self.assertEqual(len(skins), 8)
            self.assertEqual(len({pack.read(s["texture"]) for s in skins}), 8)
            self.assertEqual({s["texture"] for s in skins} | {"pack_icon.png"},
                             {path for path in pack.namelist() if path.endswith(".png")})
            hunters = ["Zoey", "Rumi", "Mira"]
            boys = ["Romance", "Baby Saja", "Jinu", "Abby", "Mystery"]
            for label, skin in zip(hunters + boys, skins):
                name = label.lower().replace(" ", "_")
                group = "Hunters" if label in hunters else "Saja Boys"
                geometry = "geometry.humanoid.customSlim" if label in hunters else "geometry.humanoid.custom"
                self.assertEqual(skin["localization_name"], name)
                self.assertEqual(skin["texture"], name + ".png")
                self.assertEqual(skin["geometry"], geometry)
                self.assertIn(f"skin.kitpop.{name}={label} - {group}", labels.splitlines())
                self.assertEqual(skin["type"], "free")
                png = pack.read(skin["texture"])
                self.assertEqual(png[16:24], (64).to_bytes(4, "big") * 2)
        self.preserve_manifests()
        bump(mod, "patch", self.root)
        validate(self.root)
        self.assertEqual(mod.manifest(self.root, "skins")["header"]["version"],
                         mod.manifest(self.root, "bp")["header"]["version"])

    def test_folklore_legends_spawn_eggs_and_models(self):
        mod = next(mod for mod in MODS if mod.id == "folklore-legends")
        self.assertEqual(mod.tag(self.root), "folklore-legends-v" + mod.version(self.root))
        self.assertTrue((self.root / "_site/folklore-legends.png").is_file())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertEqual(bp.read("pack_icon.png"), rp.read("pack_icon.png"))
            clips = json.loads(rp.read("animations/folklore_legends.animation.json"))["animations"]
            manifest = json.loads(bp.read("manifest.json"))
            script, = (module for module in manifest["modules"] if module["type"] == "script")
            self.assertIn('from "./brewing.js"', bp.read(script["entry"]).decode())
            self.assertIn('from "./cauldrons.js"', bp.read(script["entry"]).decode())
            self.assertIn("scripts/cauldrons.js", bp.namelist())
            pour = "animation.folklore_legends.cuca.pour"
            self.assertIn(pour, bp.read("scripts/brewing.js").decode())
            languages = json.loads(rp.read("texts/languages.json"))
            self.assertTrue({"en_US", "pt_BR"} <= set(languages))
            for name in ("curupira", "saci", "cuca", "mula_sem_cabeca"):
                with self.subTest(legend=name):
                    ident = "folklore_legends:" + name
                    mob = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
                    self.assertEqual(mob["description"]["identifier"], ident)
                    self.assertTrue(mob["description"]["is_spawnable"])
                    self.assertTrue(mob["description"]["is_summonable"])
                    client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
                    self.assertEqual(client["identifier"], ident)
                    self.assertIn("spawn_egg", client)
                    label = "Mula sem Cabeça" if name == "mula_sem_cabeca" else name.title()
                    for lang in languages:
                        labels = dict(line.split("=", 1) for line in rp.read(f"texts/{lang}.lang").decode().splitlines())
                        self.assertIn(label, labels[f"entity.{ident}.name"])
                        self.assertIn(label, labels[f"item.spawn_egg.entity.{ident}.name"])
                    path = f"models/entity/folklore_legends/{name}.geo.json"
                    model, = json.loads(rp.read(path))["minecraft:geometry"]
                    desc = model["description"]
                    self.assertEqual(client["geometry"]["default"], desc["identifier"])
                    skin = rp.read(client["textures"]["default"] + ".png")
                    width, height = desc["texture_width"], desc["texture_height"]
                    self.assertEqual(int.from_bytes(skin[16:20], "big"), width)
                    self.assertEqual(int.from_bytes(skin[20:24], "big"), height)
                    bones = {bone["name"] for bone in model["bones"]}
                    if name == "cuca":
                        self.assertIn("gourd", clips[pour]["bones"])
                        self.assertLessEqual(set(clips[pour]["bones"]), bones)
                    if name == "saci":
                        self.assertEqual({b for b in bones if b.endswith("leg")}, {"leg"})
                    for bone in model["bones"]:
                        if "parent" in bone:
                            self.assertIn(bone["parent"], bones)
                        for cube in bone.get("cubes", []):
                            for face in cube["uv"].values():
                                x, y = face["uv"]
                                w, h = face["uv_size"]
                                self.assertTrue(0 <= x < x+w <= width and 0 <= y < y+h <= height)
                    for layer in client["scripts"]["animate"]:
                        alias = layer if isinstance(layer, str) else next(iter(layer))
                        clip = clips[client["animations"][alias]]
                        self.assertLessEqual(set(clip["bones"]), bones)

    def test_mula_sem_cabeca_rears_before_striking(self):
        mod = next(mod for mod in MODS if mod.id == "folklore-legends")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            mob = json.loads(bp.read("entities/mula_sem_cabeca.json"))["minecraft:entity"]
            components = mob["components"]
            self.assertIn("minecraft:fire_immune", components)
            self.assertEqual(components["minecraft:health"]["max"], 48)
            self.assertEqual(components["minecraft:attack"]["damage"], 6)
            attack = components["minecraft:behavior.delayed_attack"]
            self.assertTrue(attack["track_target"])
            self.assertAlmostEqual(attack["attack_duration"] * attack["hit_delay_pct"], 0.9)
            sounds = json.loads(rp.read("sounds.json"))["entity_sounds"]["entities"]
            self.assertIn(attack["sound_event"], sounds[mob["description"]["identifier"]]["events"])
            client = json.loads(rp.read("entity/mula_sem_cabeca.entity.json"))["minecraft:client_entity"]["description"]
            self.assertIn("query.is_delayed_attacking", " ".join(client["scripts"]["pre_animation"]))
            self.assertEqual(client["materials"]["default"], "entity_emissive")
            skin = rp.read(client["textures"]["default"] + ".png")
            self.assertEqual(skin[25], 6)  # RGBA PNG carries the glow mask in its alpha channel.
            clips = json.loads(rp.read("animations/folklore_legends.animation.json"))["animations"]
            gallop = clips[client["animations"]["gallop"]]["bones"]
            rear = clips[client["animations"]["rear"]]["bones"]
            for side in ("left", "right"):
                self.assertIn(f"fore_{side}_hoof", gallop)
                self.assertIn(f"hind_{side}_hoof", gallop)
                self.assertIn(f"fore_{side}_knee", rear)
                self.assertNotIn(f"hind_{side}", rear)

    def test_folklore_legends_encounters(self):
        mod = next(mod for mod in MODS if mod.id == "folklore-legends")
        with self.packed(mod, "bp") as bp:
            for name in ("curupira", "saci", "cuca", "mula_sem_cabeca"):
                with self.subTest(legend=name):
                    mob = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
                    rule = json.loads(bp.read(f"spawn_rules/{name}.json"))["minecraft:spawn_rules"]
                    self.assertEqual(rule["description"]["identifier"], mob["description"]["identifier"])
                    condition, = rule["conditions"]
                    self.assertIn("minecraft:spawns_on_surface", condition)
                    biome = condition["minecraft:biome_filter"]
                    tags = {tag["value"] for tag in biome.get("any_of", [biome])}
                    habitats = {"cuca": {"swamp"}, "mula_sem_cabeca": {"plains", "savanna"}}
                    self.assertEqual(tags, habitats.get(name, {"forest", "jungle"}))
                    event = mob["events"][condition["minecraft:spawn_event"]["event"]]
                    natural, = event["add"]["component_groups"]
                    manual, = mob["events"]["minecraft:entity_spawned"]["add"]["component_groups"]
                    self.assertIn(manual, event["remove"]["component_groups"])
                    self.assertIn("minecraft:despawn", mob["component_groups"][natural])
                    self.assertIn("minecraft:persistent", mob["component_groups"][manual])
                    components = mob["components"]
                    if name == "saci":
                        self.assertIn("minecraft:movement.skip", components)
                        self.assertIn("minecraft:behavior.avoid_mob_type", components)
                        self.assertNotIn("minecraft:attack", components)
                        continue
                    target, = components["minecraft:behavior.nearest_attackable_target"]["entity_types"]
                    filters = target["filters"]["all_of"]
                    family = "monster" if name == "curupira" else "player"
                    self.assertIn({"test": "is_family", "subject": "other", "value": family}, filters)
                    if family == "player":
                        self.assertEqual(condition["minecraft:difficulty_filter"]["min"], "easy")
                        self.assertEqual(condition["minecraft:brightness_filter"]["max"], 7)
                        self.assertIn({"test": "is_difficulty", "operator": "!=", "value": "peaceful"}, filters)
                    if name == "cuca":
                        self.assertIn("minecraft:behavior.ranged_attack", components)
                        self.assertEqual(components["minecraft:shooter"]["def"], "minecraft:splash_potion")
                    elif name == "curupira":
                        self.assertIn("minecraft:behavior.melee_attack", components)
                        self.assertEqual(components["minecraft:attack"]["damage"], 6)

    def test_harry_disease_pack_icons(self):
        mod = next(mod for mod in MODS if mod.id == "harry-disease")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            icon = bp.read("pack_icon.png")
            self.assertEqual(icon, rp.read("pack_icon.png"))
            self.assertTrue(icon.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertEqual(int.from_bytes(icon[16:20], "big"), 256)
            self.assertEqual(int.from_bytes(icon[20:24], "big"), 256)

    def test_harry_disease_legendary_items(self):
        mod = next(mod for mod in MODS if mod.id == "harry-disease")
        self.assertEqual(mod.tag(self.root), "harry-disease-v" + mod.version(self.root))
        self.assertTrue((self.root / "_site/harry-disease.png").is_file())
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            self.assertIn("scripts/main.js", bp.namelist())
            self.assertIn("scripts/relics.js", bp.namelist())
            atlas = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
            names = rp.read("texts/en_US.lang").decode().splitlines()
            commands = bp.read("functions/harry_disease.mcfunction").decode().splitlines()
            icons = set()
            for label in ("Elder Wand", "Cloak of Invisibility", "Resurrection Stone"):
                slug = label.lower().replace(" ", "_")
                ident = "harry_disease:" + slug
                item = json.loads(bp.read(f"items/{slug}.json"))["minecraft:item"]
                self.assertEqual(item["description"]["identifier"], ident)
                self.assertEqual(item["description"]["menu_category"]["category"], "equipment")
                self.assertIn(f"give @s {ident} 1", commands)
                components = item["components"]
                self.assertEqual(components["minecraft:max_stack_size"], 1)
                self.assertEqual(components["minecraft:rarity"], "epic")
                self.assertIn("harry_disease:legendary", components["minecraft:tags"]["tags"])
                key = components["minecraft:display_name"]["value"]
                self.assertIn(f"{key}={label}", names)
                texture = components["minecraft:icon"]["textures"]["default"]
                png = rp.read(atlas[texture]["textures"] + ".png")
                self.assertTrue(png.startswith(b"\x89PNG\r\n\x1a\n"))
                icons.add(png)
                if slug == "cloak_of_invisibility":
                    self.assertEqual(components["minecraft:wearable"]["slot"], "slot.armor.chest")
                if slug == "elder_wand":
                    self.assertEqual(components["minecraft:cooldown"]["duration"], 0.5)
                    self.assertIn("harry_disease:wind_charge", components)
                    self.assertNotIn("minecraft:durability", components)
            self.assertEqual(len(icons), 3)

    def test_harry_disease_crafting_grids(self):
        mod = next(mod for mod in MODS if mod.id == "harry-disease")
        grids = {
            "elder_wand": ["D--", "-SD", "-S-"],
            "cloak_of_invisibility": ["W-W", "WWW", "WWW"],
            "resurrection_stone": ["---", "-G-", "---"],
        }
        ingredients = {"D": "diamond", "S": "stick", "W": "light_blue_wool", "G": "gold_nugget"}
        with self.packed(mod, "bp") as bp:
            for slug, grid in grids.items():
                with self.subTest(item=slug):
                    recipe = json.loads(bp.read(f"recipes/{slug}.json"))["minecraft:recipe_shaped"]
                    ident = f"harry_disease:{slug}"
                    self.assertEqual(recipe["description"]["identifier"], ident)
                    self.assertEqual(recipe["tags"], ["crafting_table"])
                    self.assertEqual(recipe["pattern"], [row.replace("-", " ") for row in grid])
                    self.assertEqual(recipe["key"], {
                        symbol: {"item": "minecraft:" + ingredients[symbol]}
                        for symbol in set("".join(grid)) - {"-"}
                    })
                    self.assertEqual(recipe["unlock"], {"context": "AlwaysUnlocked"})
                    self.assertEqual(recipe["result"], {"item": ident, "count": 1})

    def test_horror_server_spawn_eggs_resolve_to_textured_models(self):
        mod = next(mod for mod in MODS if mod.id == "horror-server")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            names = rp.read("texts/en_US.lang").decode().splitlines()
            for character in ("cat_in_the_hat", "thing_1", "thing_2"):
                with self.subTest(character=character):
                    ident = "horror_server:" + character
                    entity = json.loads(bp.read(f"entities/horror_server/{character}.json"))["minecraft:entity"]
                    self.assertEqual(entity["description"]["identifier"], ident)
                    self.assertTrue(entity["description"]["is_spawnable"])
                    self.assertTrue(entity["description"]["is_summonable"])
                    client_path = f"entity/horror_server/{character}.entity.json"
                    client = json.loads(rp.read(client_path))["minecraft:client_entity"]["description"]
                    self.assertEqual(client["identifier"], ident)
                    self.assertIn("spawn_egg", client)
                    self.assertTrue(any(line.startswith(f"item.spawn_egg.entity.{ident}.name=Spawn ")
                                        for line in names))
                    geometry_path = f"models/entity/horror_server/{character}.geo.json"
                    model, = json.loads(rp.read(geometry_path))["minecraft:geometry"]
                    desc = model["description"]
                    self.assertEqual(client["geometry"]["default"], desc["identifier"])
                    skin = rp.read(client["textures"]["default"] + ".png")
                    self.assertEqual(skin[:8], b"\x89PNG\r\n\x1a\n")
                    width, height = desc["texture_width"], desc["texture_height"]
                    self.assertEqual(int.from_bytes(skin[16:20], "big"), width)
                    self.assertEqual(int.from_bytes(skin[20:24], "big"), height)
                    for bone in model["bones"]:
                        for cube in bone.get("cubes", []):
                            for face in cube["uv"].values():
                                x, y = face["uv"]
                                w, h = face["uv_size"]
                                self.assertTrue(0 <= x < x+w <= width and 0 <= y < y+h <= height)

    def test_horror_server_natural_spawn_rules(self):
        mod = next(mod for mod in MODS if mod.id == "horror-server")
        with self.packed(mod, "bp") as bp:
            for name in ("cat_in_the_hat", "thing_1", "thing_2"):
                with self.subTest(name=name):
                    rule = json.loads(bp.read(f"spawn_rules/horror_server_{name}.json"))["minecraft:spawn_rules"]
                    mob = json.loads(bp.read(f"entities/horror_server/{name}.json"))["minecraft:entity"]
                    self.assertEqual(rule["description"]["identifier"], mob["description"]["identifier"])
                    self.assertEqual(rule["description"]["population_control"], "monster")
                    condition, = rule["conditions"]
                    self.assertIn("minecraft:spawns_on_surface", condition)
                    self.assertIn("minecraft:spawns_underground", condition)
                    self.assertEqual(condition["minecraft:brightness_filter"]["max"], 7)
                    self.assertEqual(condition["minecraft:difficulty_filter"], {"min": "easy", "max": "hard"})
                    self.assertEqual(condition["minecraft:herd"], {"min_size": 1, "max_size": 1})
                    event = mob["events"][condition["minecraft:spawn_event"]["event"]]
                    natural, = event["add"]["component_groups"]
                    manual, = mob["events"]["minecraft:entity_spawned"]["add"]["component_groups"]
                    self.assertIn(manual, event["remove"]["component_groups"])
                    self.assertIn("minecraft:despawn", mob["component_groups"][natural])
                    self.assertIn("minecraft:persistent", mob["component_groups"][manual])
                    self.assertNotIn("minecraft:persistent", mob["components"])

    def test_horror_server_pursuit_and_animation_bindings(self):
        mod = next(mod for mod in MODS if mod.id == "horror-server")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            clips = json.loads(rp.read("animations/horror_server.animation.json"))["animations"]
            attacks = json.loads(rp.read("animations/horror_server_attacks.animation.json"))["animations"]
            controllers = json.loads(rp.read("animation_controllers/horror_server_melee.controller.json"))["animation_controllers"]
            for name in ("cat_in_the_hat", "thing_1", "thing_2"):
                with self.subTest(name=name):
                    mob = json.loads(bp.read(f"entities/horror_server/{name}.json"))["minecraft:entity"]
                    components = mob["components"]
                    target, = (key for key in components if key.startswith("minecraft:behavior.") and "target" in key)
                    self.assertEqual(target, "minecraft:behavior.nearest_attackable_target")
                    players, = components[target]["entity_types"]
                    self.assertIn({"test": "is_family", "subject": "other", "value": "player"},
                                  players["filters"]["all_of"])
                    melee = components["minecraft:behavior.melee_attack"]
                    self.assertLess(melee["priority"], components["minecraft:behavior.random_stroll"]["priority"])
                    self.assertTrue(melee["track_target"])
                    self.assertEqual(components["minecraft:attack"]["damage"], 2 if name == "thing_2" else 1)
                    walk_nav = components["minecraft:navigation.walk"]
                    self.assertTrue(walk_nav["can_open_doors"])
                    self.assertTrue(walk_nav["can_pass_doors"])
                    self.assertIn("minecraft:annotation.open_door", components)
                    box = components["minecraft:collision_box"]
                    # Allow for the open door panel along the edge of the block.
                    self.assertLessEqual(box["width"], 1 - 2 * (3 / 16))
                    self.assertLess(box["height"], 2)
                    self.assertGreater(components["minecraft:movement"]["value"], 0)

                    client_path = f"entity/horror_server/{name}.entity.json"
                    client = json.loads(rp.read(client_path))["minecraft:client_entity"]["description"]
                    model_path = f"models/entity/horror_server/{name}.geo.json"
                    model, = json.loads(rp.read(model_path))["minecraft:geometry"]
                    bones = {bone["name"] for bone in model["bones"]}
                    layers = client["scripts"]["animate"]
                    self.assertIn("melee", layers)
                    active = {alias for entry in layers if isinstance(entry, dict) for alias in entry}
                    self.assertTrue({"idle", "walk"} <= active)
                    for alias in active:
                        clip = clips[client["animations"][alias]]
                        self.assertTrue(clip["loop"])
                        self.assertTrue(set(clip["bones"]) <= bones)
                    walk = clips[client["animations"]["walk"]]["bones"]
                    self.assertTrue({"left_leg", "right_leg", "left_arm", "right_arm"} <= walk.keys())

                    controller = controllers[client["animations"]["melee"]]
                    states = controller["states"]
                    self.assertEqual(controller["initial_state"], "ready")
                    self.assertEqual(states["ready"]["transitions"], [{"striking": "variable.attack_time > 0.0"}])
                    self.assertIn("query.all_animations_finished", states["striking"]["transitions"][0]["ready"])
                    alias, = states["striking"]["animations"]
                    attack = attacks[client["animations"][alias]]
                    self.assertFalse(attack.get("loop", False))
                    self.assertLess(attack["animation_length"], melee["cooldown_time"])
                    self.assertTrue(attack["bones"].keys() <= bones)
                    for channel in attack["bones"].values():
                        poses = channel["rotation"]
                        self.assertEqual(poses["0.0"], [0, 0, 0])
                        self.assertTrue(any(any(rotation) for rotation in poses.values()))
                        self.assertEqual(poses[str(attack["animation_length"])], [0, 0, 0])

    def test_mobs_only_ship_in_horror_kids_and_crafting_only_in_kit(self):
        kit, horror = MODS[:2]
        with self.packed(kit, "bp") as bp, self.packed(kit, "rp") as rp:
            self.assertFalse(any("toorantula" in path for path in bp.namelist() + rp.namelist()))
            self.assertNotIn("toorantula", rp.read("texts/en_US.lang").decode())
            self.assertIn("blocks/chaos_table.json", bp.namelist())
            self.assertIn("scripts/main.js", bp.namelist())
        with self.packed(horror, "bp") as bp, self.packed(horror, "rp") as rp:
            self.assertFalse(any(path.startswith(("recipes/", "blocks/")) for path in bp.namelist()))
            self.assertIn("scripts/main.js", bp.namelist())
            self.assertNotIn("scripts/chaos_logic.js", bp.namelist())
            self.assertNotIn("chaos_table", rp.read("texts/en_US.lang").decode())
            entity = json.loads(bp.read("entities/toorantula_teerantula.json"))["minecraft:entity"]
            identifier = entity["description"]["identifier"]
            self.assertEqual(identifier, "horror_kids:toorantula_teerantula")
            loot = json.loads(bp.read(entity["components"]["minecraft:loot"]["table"]))
            self.assertEqual(loot["pools"][0]["entries"][0]["functions"][1]["id"], identifier)
            client = json.loads(rp.read("entity/toorantula_teerantula.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(client["identifier"], identifier)
            models = [json.loads(rp.read(p)) for p in rp.namelist() if p.startswith("models/entity/")]
            geometries = {g["description"]["identifier"] for model in models for g in model["minecraft:geometry"]}
            self.assertTrue(set(client["geometry"].values()) <= geometries)
            animations = json.loads(rp.read("animations/toorantula_teerantula.animation.json"))["animations"]
            self.assertTrue(set(client["animations"].values()) <= animations.keys())
            controllers = json.loads(rp.read("render_controllers/toorantula_teerantula.render_controllers.json"))["render_controllers"]
            self.assertEqual(set(client["render_controllers"]), controllers.keys())
            self.assertIn(f"entity.{identifier}.name=Toorantula Teerantula", rp.read("texts/en_US.lang").decode())

    def test_cat_switches_between_wandering_and_player_pointing(self):
        mod = next(mod for mod in MODS if mod.id == "deep-down-secrets")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            entity = json.loads(bp.read("entities/cat_in_the_hat.json"))["minecraft:entity"]
            groups = entity["component_groups"]
            roam, point = "deep_down_secrets:wander", "deep_down_secrets:point"
            flag = "deep_down_secrets:is_pointing"
            self.assertTrue(entity["description"]["properties"][flag]["client_sync"])
            self.assertIn("minecraft:behavior.random_stroll", groups[roam])
            self.assertIn("minecraft:behavior.look_at_player", groups[point])
            self.assertEqual(groups[point]["minecraft:movement"]["value"], 0)
            for active, next_group in [(roam, point), (point, roam)]:
                actions = entity["events"][next_group]["sequence"]
                self.assertTrue(any(active in act.get("remove", {}).get("component_groups", []) for act in actions))
                enter = actions[-1]
                self.assertIn(next_group, enter["add"]["component_groups"])
                self.assertEqual(enter["set_property"][flag], next_group == point)

            client = json.loads(rp.read("entity/cat_in_the_hat.entity.json"))["minecraft:client_entity"]["description"]
            aliases = client["animations"]
            controllers = json.loads(rp.read("animation_controllers/cat_in_the_hat.controller.json"))["animation_controllers"]
            controller = controllers[aliases[client["scripts"]["animate"][0]]]
            states = controller["states"]
            condition = f"query.property('{flag}')"
            self.assertEqual(states["roaming"]["transitions"], [{"pointing": condition}])
            self.assertEqual(states["pointing"]["transitions"], [{"roaming": "!" + condition}])
            clips = json.loads(rp.read("animations/cat_in_the_hat.animation.json"))["animations"]
            geometry, = json.loads(rp.read("models/entity/cat_in_the_hat.geo.json"))["minecraft:geometry"]
            bones = {bone["name"] for bone in geometry["bones"]}
            for state in states.values():
                for entry in state["animations"]:
                    alias = entry if isinstance(entry, str) else next(iter(entry))
                    self.assertTrue(clips[aliases[alias]]["bones"].keys() <= bones)

    def test_cat_dialogue_is_private_and_localized(self):
        mod = next(mod for mod in MODS if mod.id == "deep-down-secrets")
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            cat = json.loads(bp.read("entities/cat_in_the_hat.json"))["minecraft:entity"]
            lang = dict(line.split("=", 1) for line in rp.read("texts/en_US.lang").decode().splitlines() if "=" in line)
        events = cat["events"]
        point = events["deep_down_secrets:point"]["sequence"][-1]["trigger"]
        hunt = cat["component_groups"]["deep_down_secrets:hunt"]["minecraft:on_target_acquired"]["event"]
        lines = set()
        for cue, selector in [(point, "@p[r=7,m=!spectator]"), (hunt, "@p[r=16,m=!creative,m=!spectator]")]:
            for option in events[cue]["randomize"]:
                command, recipient, message = option["queue_command"]["command"].split(" ", 2)
                self.assertEqual((command, recipient), ("tellraw", selector))
                parts = json.loads(message)["rawtext"]
                for part in parts:
                    if "translate" in part:
                        self.assertIn(part["translate"], lang)
                lines.add(lang[parts[-1]["translate"]])
        self.assertEqual(len(lines), 5)
        self.assertNotIn("dress", " ".join(lines).lower())

    def test_cat_drops_both_wool_colours(self):
        mod = next(mod for mod in MODS if mod.id == "deep-down-secrets")
        with self.packed(mod, "bp") as bp:
            cat = json.loads(bp.read("entities/cat_in_the_hat.json"))["minecraft:entity"]
            loot = json.loads(bp.read(cat["components"]["minecraft:loot"]["table"]))
        drops = []
        for pool in loot["pools"]:
            self.assertEqual(pool["rolls"], 1)
            self.assertFalse(pool.get("conditions"))
            entry, = pool["entries"]
            self.assertEqual(entry["type"], "item")
            self.assertFalse(entry.get("conditions"))
            self.assertEqual(entry["functions"], [{"function": "set_count", "count": {"min": 1, "max": 3}}])
            drops.append(entry["name"])
        self.assertCountEqual(drops, ["minecraft:black_wool", "minecraft:white_wool"])

    def test_cat_daylight_nightfall_and_retaliation(self):
        mod = next(mod for mod in MODS if mod.id == "deep-down-secrets")
        with self.packed(mod, "bp") as bp:
            cat = json.loads(bp.read("entities/cat_in_the_hat.json"))["minecraft:entity"]
        groups = cat["component_groups"]
        roam, point, hunt = ("deep_down_secrets:" + name for name in ("wander", "point", "hunt"))
        base = cat["components"]

        def matches(rule, facts):
            if "all_of" in rule:
                return all(matches(child, facts) for child in rule["all_of"])
            if "any_of" in rule:
                return any(matches(child, facts) for child in rule["any_of"])
            actual, expected = facts[rule["test"]], rule["value"]
            op = rule.get("operator", "==")
            if op == "<=":
                return actual <= expected
            if op == ">":
                return actual > expected
            self.assertEqual(op, "==")
            return actual == expected

        for state, day, distance, targeted, expected in [
            (None, True, 3, False, roam), (None, False, 3, False, hunt),
            (roam, True, 6, False, point), (roam, True, 3, True, None),
            (point, True, 7, False, None), (point, True, 8, False, roam),
            (point, True, 3, True, roam), (point, False, 3, False, hunt),
            (roam, False, 3, False, hunt), (roam, False, 20, False, hunt),
            (hunt, False, 3, True, None), (hunt, True, 3, True, roam),
        ]:
            with self.subTest(state=state, day=day, distance=distance, targeted=targeted):
                facts = dict(is_daytime=day, distance_to_nearest_player=distance, has_target=targeted)
                components = base if state is None else groups[state]
                triggers = components["minecraft:environment_sensor"]["triggers"]
                self.assertEqual([t["event"] for t in triggers if matches(t["filters"], facts)],
                                 [expected] if expected else [])

        nearest = "minecraft:behavior.nearest_attackable_target"
        for components in (base, groups[roam], groups[point]):
            self.assertNotIn(nearest, components)
        player = {"test": "is_family", "subject": "other", "value": "player"}
        revenge, = base["minecraft:behavior.hurt_by_target"]["entity_types"]
        prey, = groups[hunt][nearest]["entity_types"]
        for entry, day in [(revenge, True), (prey, False)]:
            self.assertIn(player, entry["filters"]["all_of"])
            self.assertIn({"test": "is_daytime", "value": day}, entry["filters"]["all_of"])
            self.assertTrue(entry["reevaluate_description"])
        self.assertEqual(prey["max_dist"], 16)
        self.assertTrue(groups[hunt][nearest]["must_see"])
        self.assertEqual(base["minecraft:health"], {"value": 60, "max": 60})
        self.assertEqual(base["minecraft:attack"]["damage"], 1)
        self.assertEqual(base["minecraft:behavior.melee_attack"]["speed_multiplier"], 1.05)
        reset, remove, _ = cat["events"][roam]["sequence"]
        self.assertEqual(reset, {"filters": {"test": "has_component", "value": nearest}, "reset_target": {}})
        self.assertIn(hunt, remove["remove"]["component_groups"])
        remove, enter = cat["events"][hunt]["sequence"]
        self.assertEqual(set(remove["remove"]["component_groups"]), {roam, point})
        self.assertIn(hunt, enter["add"]["component_groups"])
        self.assertFalse(enter["set_property"]["deep_down_secrets:is_pointing"])

    def test_each_mod_bumps_independently_and_site_keeps_all(self):
        self.addCleanup(build_site, self.root)
        self.preserve_manifests()
        kit, horror = MODS[:2]
        kit_before = [kit.manifest(self.root, kind) for kind in ("bp", "rp")]
        horror_version = horror.manifest(self.root, "bp")["header"]["version"]
        next_horror = f"{horror_version[0]}.{horror_version[1] + 1}.0"
        kit_version = kit.manifest(self.root, "bp")["header"]["version"]
        next_kit = f"{kit_version[0]}.{kit_version[1]}.{kit_version[2] + 1}"
        horror_ids = [horror.manifest(self.root, kind)["header"]["uuid"] for kind in ("bp", "rp")]
        bump(horror, "minor", self.root)
        self.assertEqual(horror.version(self.root), next_horror)
        self.assertEqual([kit.manifest(self.root, kind) for kind in ("bp", "rp")], kit_before)
        self.assertEqual([horror.manifest(self.root, kind)["header"]["uuid"] for kind in ("bp", "rp")], horror_ids)
        self.assertEqual(horror.tag(self.root), "horror-kids-v" + next_horror)
        self.assertEqual(kit.tag(self.root), "v" + kit.version(self.root))
        bump(kit, "patch", self.root)
        self.assertEqual(kit.version(self.root), next_kit)
        self.assertEqual(horror.version(self.root), next_horror)
        validate(self.root)
        package(self.root)
        build_site(self.root)
        catalog = json.loads((self.root / "_site/mods.json").read_text())
        self.assertEqual(catalog[kit.id]["version"], next_kit)
        self.assertEqual(catalog[horror.id]["version"], next_horror)

    def test_horror_kids_includes_all_mobs_and_complete_kraken_resources(self):
        mod = MODS[1]
        with self.packed(mod, "bp") as bp, self.packed(mod, "rp") as rp:
            manifest = json.loads(bp.read("manifest.json"))
            self.assertEqual([m["type"] for m in manifest["modules"]], ["data", "script"])
            self.assertEqual(manifest["dependencies"][1:],
                             [{"module_name": "@minecraft/server", "version": "2.0.0"}])
            script = manifest["modules"][1]
            self.assertEqual(script["language"], "javascript")
            self.assertIn(script["entry"], bp.namelist())
            self.assertIn("scripts/spawning.js", bp.namelist())
            self.assertEqual({p for p in bp.namelist() if p.startswith("spawn_rules/")},
                             {"spawn_rules/kraken.json", "spawn_rules/toorantula_teerantula.json"})
            self.assertEqual({p for p in bp.namelist() if p.startswith("entities/")},
                             {"entities/kraken.json", "entities/toorantula_teerantula.json",
                              "entities/light_saver.json", "entities/blantern.json"})
            entity = json.loads(bp.read("entities/kraken.json"))["minecraft:entity"]
            self.assertEqual(entity["description"]["identifier"], "horror_kids:kraken")
            self.assertNotIn("runtime_identifier", entity["description"])
            components = entity["components"]
            self.assertEqual(components["minecraft:health"], {"value": 600, "max": 600})
            self.assertEqual(components["minecraft:boss"]["name"], "Kraken")
            self.assertEqual(components["minecraft:boss"]["hud_range"], 55)
            breath = components["minecraft:breathable"]
            self.assertTrue(breath["breathes_water"])
            self.assertTrue(breath["breathes_air"])
            self.assertFalse(breath["breathes_lava"])
            self.assertEqual(breath["total_supply"], 15)
            self.assertGreaterEqual(breath["suffocate_time"], 0)
            navigation = components["minecraft:navigation.generic"]
            self.assertTrue(navigation["can_swim"])
            self.assertFalse(navigation["can_walk"])
            self.assertFalse(navigation["can_breach"])
            self.assertEqual(components["minecraft:attack"]["effect_name"], "wither")
            self.assertLess(components["minecraft:behavior.melee_attack"]["priority"],
                            components["minecraft:behavior.random_swim"]["priority"])
            self.assertFalse(any(key.startswith("minecraft:behavior.squid_") for key in components))
            self.assertNotIn("minecraft:despawn", components)
            self.assertNotIn("minecraft:persistent", components)
            self.assertIn("minecraft:persistent", entity["component_groups"]["horror_kids:manual"])
            json.loads(bp.read(components["minecraft:loot"]["table"]))
            client = json.loads(rp.read("entity/kraken.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(client["identifier"], entity["description"]["identifier"])
            model = json.loads(rp.read("models/entity/kraken.geo.json"))["minecraft:geometry"][0]
            self.assertEqual(client["geometry"]["default"], model["description"]["identifier"])
            bones = {bone["name"] for bone in model["bones"]}
            self.assertEqual(len([name for name in bones if name.startswith("tentacle") and not name.endswith("_anchor")]), 24)
            for bone in model["bones"]:
                if "parent" in bone:
                    self.assertIn(bone["parent"], bones)
            animations = json.loads(rp.read("animations/kraken.animation.json"))["animations"]
            for name in client["animations"].values():
                self.assertTrue(animations[name]["bones"].keys() <= bones)
                self.assertNotIn("variable.squid", json.dumps(animations[name]))
            texture = rp.read(client["textures"]["default"] + ".png")
            self.assertEqual(texture[:8], b"\x89PNG\r\n\x1a\n")
            controllers = json.loads(rp.read("render_controllers/kraken.render_controllers.json"))["render_controllers"]
            self.assertTrue(set(client["render_controllers"]) <= controllers.keys())
            self.assertIn("entity.horror_kids:kraken.name=Kraken", rp.read("texts/en_US.lang").decode())
        for other in MODS[:1]:
            with self.packed(other, "bp") as pack:
                self.assertFalse(any("kraken" in path for path in pack.namelist()))

    def test_blantern_flight_fireballs_and_resources_ship_together(self):
        with self.packed(MODS[1], "bp") as bp, self.packed(MODS[1], "rp") as rp:
            entity = json.loads(bp.read("entities/blantern.json"))["minecraft:entity"]
            self.assertTrue(entity["description"]["is_spawnable"])
            self.assertTrue(entity["description"]["is_summonable"])
            components = entity["components"]
            for key in ("can_fly", "movement.hover", "navigation.hover", "behavior.random_hover"):
                self.assertIn("minecraft:" + key, components)
            self.assertFalse(components["minecraft:physics"]["has_gravity"])
            target = components["minecraft:behavior.nearest_attackable_target"]["entity_types"][0]
            self.assertEqual(target["filters"], {"test": "is_family", "subject": "other", "value": "player"})
            self.assertEqual(components["minecraft:health"], {"value": 16, "max": 16})
            self.assertNotIn("minecraft:behavior.ranged_attack", components)
            fire = components["minecraft:behavior.fire_at_target"]
            self.assertEqual(fire["projectile_def"], "minecraft:dragon_fireball")
            self.assertEqual(fire["attack_range"], [0, 18])
            self.assertEqual(fire["owner_anchor"], 0)
            self.assertGreater(fire["post_shoot_delay"], 0)
            self.assertIn("scripts/blantern.js", bp.namelist())
            main = bp.read("scripts/main.js").decode()
            for event in ("projectileHitEntity", "projectileHitBlock"):
                self.assertIn(f"{event}.subscribe(onBlanternImpact)", main)

            client = json.loads(rp.read("entity/blantern.entity.json"))["minecraft:client_entity"]["description"]
            self.assertEqual(client["identifier"], entity["description"]["identifier"])
            self.assertIn("spawn_egg", client)
            self.assertIn("item.spawn_egg.entity.horror_kids:blantern.name=Spawn Blantern",
                          rp.read("texts/en_US.lang").decode())
            model = json.loads(rp.read("models/entity/blantern.geo.json"))["minecraft:geometry"][0]
            self.assertEqual(model["description"]["identifier"], client["geometry"]["default"])
            self.assertIn(client["textures"]["default"] + ".png", rp.namelist())
            controllers = json.loads(rp.read("render_controllers/blantern.render_controllers.json"))
            self.assertTrue(set(client["render_controllers"]) <= controllers["render_controllers"].keys())
            bones = {bone["name"]: bone for bone in model["bones"]}
            # The charge between the teeth must land on the server's launch
            # point after the body moves back, even when the aim bone turns.
            mouth = bones["charge"]["pivot"]
            self.assertEqual(bones["charge"]["parent"], "body")
            self.assertEqual(bones["body"]["pivot"], mouth)
            self.assertEqual(bones["body"]["parent"], "aim")
            self.assertEqual(bones["aim"]["pivot"], [v * 16 for v in fire["owner_offset"]])
            self.assertEqual(bones["aim"]["pivot"], [mouth[0], mouth[1], 0])
            setup = " ".join(client["scripts"]["pre_animation"])
            self.assertIn("query.facing_target_to_range_attack", setup)
            self.assertIn(f"query.delta_time / {fire['pre_shoot_delay']}", setup)
            clips = json.loads(rp.read("animations/blantern.animation.json"))["animations"]
            for alias in client["scripts"]["animate"]:
                animated = clips[client["animations"][alias]]["bones"]
                self.assertTrue({"lamp_left", "lamp_right", "jaw", "charge"} <= animated.keys() <= bones.keys())
                self.assertIn("variable.blantern_open", animated["jaw"]["rotation"][0])
                self.assertEqual(animated["body"]["position"][2], f"{-mouth[2]} * variable.blantern_open")
                self.assertIn("variable.blantern_charge", animated["charge"]["scale"])

    def test_duplicate_identities_and_cross_mod_dependencies_are_rejected(self):
        self.preserve_manifests()
        kit, horror = MODS[:2]
        path = horror.pack_dir(self.root, "bp") / "manifest.json"
        original = horror.manifest(self.root, "bp")
        manifest = json.loads(json.dumps(original))
        manifest["header"]["uuid"] = kit.manifest(self.root, "bp")["header"]["uuid"]
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate(self.root)
        manifest = json.loads(json.dumps(original))
        manifest["dependencies"][0]["uuid"] = kit.manifest(self.root, "rp")["header"]["uuid"]
        path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, "dependencies differ"):
            validate(self.root)

    def test_rebuilding_removes_stale_files_from_existing_archive(self):
        kit = MODS[0]
        archive = self.root / "dist" / f"{kit.package}-BP-{kit.version(self.root)}.mcpack"
        with ZipFile(archive, "a") as pack:
            pack.writestr("entities/removed_mob.json", "{}")
        package(self.root)
        with self.packed(kit, "bp") as pack:
            self.assertNotIn("entities/removed_mob.json", pack.namelist())


if __name__ == "__main__":
    unittest.main()
