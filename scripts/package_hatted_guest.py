"""Validate and build the standalone local add-on without changing the public catalogue."""
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile
from packs import ROOT, write_pack, write_zip


def validate(bp, rp):
    for pack in (bp, rp):
        assert pack.testzip() is None
        for name in pack.namelist():
            if name.endswith(".json"):
                json.loads(pack.read(name))
        assert pack.read("pack_icon.png").startswith(b"\x89PNG")
    behavior = json.loads(bp.read("manifest.json"))
    resources = json.loads(rp.read("manifest.json"))["header"]
    assert behavior["dependencies"][0] == {k: resources[k] for k in ("uuid", "version")}
    assert behavior["header"]["version"] == resources["version"]
    assert behavior["modules"][1]["entry"] in bp.namelist()
    server = json.loads(bp.read("entities/guest.json"))["minecraft:entity"]
    client = json.loads(rp.read("entity/guest.entity.json"))["minecraft:client_entity"]["description"]
    assert server["description"]["identifier"] == client["identifier"]
    geometry = json.loads(rp.read("models/entity/guest.geo.json"))["minecraft:geometry"][0]
    desc = geometry["description"]
    assert desc["identifier"] == client["geometry"]["default"]
    assert client["textures"]["default"]+".png" in rp.namelist()
    bones = {b["name"] for b in geometry["bones"]}
    assert len(bones) == 43
    for bone in geometry["bones"]:
        assert bone.get("parent", "root") in bones
        for cube in bone.get("cubes", []):
            assert min(cube["size"]) > 0 and len(cube["uv"]) == 6
            for face in cube["uv"].values():
                bounds = (desc["texture_width"], desc["texture_height"])
                for start, size, limit in zip(face["uv"], face["uv_size"], bounds):
                    assert 0 <= start < start+size <= limit
    clips = {}
    for name in rp.namelist():
        if name.startswith("animations/"):
            clips.update(json.loads(rp.read(name))["animations"])
    for clip in clips.values():
        assert set(clip["bones"]) <= bones
    controller = json.loads(rp.read("animation_controllers/guest.json"))["animation_controllers"]
    assert set(client["animations"].values()) == set(clips) | set(controller)
    states = controller[client["animations"]["pose"]]["states"]
    assert len(states)-1 == server["description"]["properties"]["hattedguest:pose"]["range"][1]
    assert set(states) <= set(client["animations"])
    render = json.loads(rp.read("render_controllers/guest.json"))["render_controllers"]
    assert set(client["render_controllers"]) == set(render)
    sounds = json.loads(rp.read("sounds/sound_definitions.json"))["sound_definitions"]
    assert len(sounds) == 16
    files = {s["name"]+".ogg" for event in sounds.values() for s in event["sounds"]}
    assert len(files) == 33
    assert all(rp.read(name).startswith(b"OggS") for name in files)
    icons = json.loads(rp.read("textures/item_texture.json"))["texture_data"]
    for path in bp.namelist():
        if path.startswith("items/"):
            item = json.loads(bp.read(path))["minecraft:item"]
            icon = item["components"]["minecraft:icon"]["textures"]["default"]
            assert icons[icon]["textures"]+".png" in rp.namelist()
            for locale in ("en_US", "ru_RU"):
                assert item["components"]["minecraft:display_name"]["value"]+"=" in rp.read("texts/"+locale+".lang").decode()


def main():
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    folders = [ROOT / ("hatted_guest_"+kind) for kind in ("bp","rp")]
    version = ".".join(map(str, json.loads((folders[0]/"manifest.json").read_text())["header"]["version"]))
    packs = []
    for kind, folder in zip(("BP","RP"), folders):
        output = dist / f"Hatted-Guest-{kind}-{version}.mcpack"
        write_pack(output, folder)
        packs.append(output)
    addon = dist / f"Hatted-Guest-{version}.mcaddon"
    write_zip(addon, [(p,p.name) for p in packs])
    with ZipFile(addon) as archive:
        assert archive.testzip() is None
        assert len(archive.namelist()) == 2
        with ZipFile(BytesIO(archive.read(packs[0].name))) as bp, ZipFile(BytesIO(archive.read(packs[1].name))) as rp:
            validate(bp, rp)
            print(f"Validated {len(bp.namelist())} behaviour and {len(rp.namelist())} resource files in {addon}")


if __name__ == "__main__":
    main()
