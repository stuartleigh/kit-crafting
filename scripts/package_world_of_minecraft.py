"""Build the standalone World of Minecraft add-on without publishing to the site."""
from io import BytesIO
import json
from zipfile import ZipFile

from packs import ROOT, write_pack, write_zip


def verify(bp, rp):
    for pack in (bp, rp):
        assert pack.testzip() is None
        for name in pack.namelist():
            if name.endswith(".json"):
                json.loads(pack.read(name))
            elif name.endswith(".png"):
                assert pack.read(name).startswith(b"\x89PNG")
    manifests = [json.loads(p.read("manifest.json")) for p in (bp, rp)]
    behavior, resources = manifests
    version = behavior["header"]["version"]
    sections = [entry for m in manifests for entry in [m["header"], *m["modules"]]]
    assert len({s["uuid"] for s in sections}) == len(sections)
    assert all(s["version"] == version for s in sections)
    assert behavior["dependencies"][0] == {"uuid": resources["header"]["uuid"], "version": version}
    assert behavior["modules"][1]["entry"] in bp.namelist()
    assert "scripts/rescue.js" in bp.namelist()
    hud = json.loads(rp.read("ui/hud_screen.json"))
    assert hud["wom_stack"]["anchor_from"] == hud["wom_stack"]["anchor_to"] == "bottom_right"
    assert hud["wom_stack_factory"]["factory"]["name"] == "hud_actionbar_text_factory"
    item = json.loads(bp.read("items/quest_book.json"))["minecraft:item"]
    recipe = json.loads(bp.read("recipes/quest_book.json"))["minecraft:recipe_shapeless"]
    assert item["description"]["identifier"] == recipe["result"]["item"] == "wom:quest_book"
    texture = item["components"]["minecraft:icon"]["textures"]["default"]
    path = json.loads(rp.read("textures/item_texture.json"))["texture_data"][texture]["textures"]
    assert path+".png" in rp.namelist()
    for image in ["quest", "bolt"]:
        assert "textures/ui/wom/"+image+".png" in rp.namelist()
    givers = bp.read("scripts/givers.js").decode()
    lang = rp.read("texts/en_US.lang").decode()
    for name in ("tinker_pip", "ranger_fern", "captain_flint"):
        entity, client, bones = verify_actor(bp, rp, name, "givers")
        assert f"wom:{name}" in givers and f"entity.wom:{name}.name=" in lang
        assert f"textures/ui/wom/{name}.png" in rp.namelist()
        assert entity["description"]["is_spawnable"] and "spawn_egg" in client
        assert "quest_mark" in bones
        components = entity["components"]
        assert "wom_quest_giver" in components["minecraft:type_family"]["family"]
        talk = components["minecraft:interact"]["interactions"][0]
        assert talk["interact_text"] + "=Talk" in lang
        assert talk["on_interact"]["event"] == "wom:talk" and "wom:talk" in entity["events"]
    entity, client, bones = verify_actor(bp, rp, "bolt", "bolt")
    controllers = json.loads(rp.read("render_controllers/bolt.json"))["render_controllers"]
    assert set(controllers) == set(client["render_controllers"])
    for controller in controllers.values():
        assert all(set(v) <= bones for v in controller["part_visibility"])
    for event in entity["events"].values():
        for action in event.values():
            assert set(action["component_groups"]) <= set(entity["component_groups"])


def verify_actor(bp, rp, name, animations):
    entity = json.loads(bp.read(f"entities/{name}.json"))["minecraft:entity"]
    client = json.loads(rp.read(f"entity/{name}.entity.json"))["minecraft:client_entity"]["description"]
    assert entity["description"]["identifier"] == client["identifier"] == f"wom:{name}"
    assert client["textures"]["default"]+".png" in rp.namelist()
    rig = json.loads(rp.read(f"models/entity/{name}.geo.json"))["minecraft:geometry"][0]
    assert rig["description"]["identifier"] == client["geometry"]["default"]
    bones = set()
    for bone in rig["bones"]:
        assert "parent" not in bone or bone["parent"] in bones
        assert bone["name"] not in bones
        bones.add(bone["name"])
        for cube in bone.get("cubes", []):
            assert min(cube["size"]) > 0
            assert len(cube["uv"]) == 6
            for face in cube["uv"].values():
                assert all(0 <= p < p+d <= 64 for p,d in zip(face["uv"],face["uv_size"]))
    clips = json.loads(rp.read(f"animations/{animations}.json"))["animations"]
    assert set(clips) == set(client["animations"].values())
    assert all(set(c["bones"]) <= bones for c in clips.values())
    return entity, client, bones


def main():
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    manifest = json.loads((ROOT/"world_of_minecraft_bp/manifest.json").read_text())
    version = ".".join(map(str, manifest["header"]["version"]))
    files = []
    for kind in ("BP","RP"):
        path = dist/f"World-of-Minecraft-{kind}-{version}.mcpack"
        write_pack(path, ROOT/("world_of_minecraft_"+kind.lower()))
        files.append((path,path.name))
    target = dist/f"World-of-Minecraft-{version}.mcaddon"
    write_zip(target, files)
    with ZipFile(target) as addon:
        assert addon.testzip() is None and len(addon.namelist()) == 2
        with ZipFile(BytesIO(addon.read(files[0][1]))) as bp, ZipFile(BytesIO(addon.read(files[1][1]))) as rp:
            verify(bp,rp)
    print("Verified",target)


if __name__ == "__main__":
    main()
