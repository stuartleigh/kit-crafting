# /// script
# dependencies = ["numpy", "soundfile>=0.13"]
# ///
"""Build a local Kit-Pop edition from a supplied recording of Takedown."""

import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from packs import MODS, ROOT, validate, write_pack, write_zip


def encode(source, destination):
    import numpy as np
    import soundfile as sf

    samples, rate = sf.read(source, dtype="float32", always_2d=True)
    # Positional jukebox audio needs mono. Leave headroom for Vorbis peaks.
    mono = samples.mean(axis=1)
    peak = np.max(np.abs(mono))
    if not np.isfinite(peak) or peak == 0:
        raise ValueError("Expected an audible recording")
    mono *= min(1, 0.85 / peak)
    # Finish on a game tick without cutting off the tail of the recording.
    if rate % 20:
        raise ValueError("Expected a sample rate divisible by 20")
    mono = np.pad(mono, (0, -len(mono) % (rate // 20)))
    with sf.SoundFile(destination, "w", rate, 1, subtype="VORBIS", compression_level=0.35) as out:
        for offset in range(0, len(mono), 4096):
            out.write(mono[offset:offset + 4096])
    if sf.info(destination).frames != len(mono):
        raise ValueError("Incomplete Vorbis recording")
    return len(mono) / rate


def build_takedown(source, root=ROOT):
    validate(root)
    mod = next(m for m in MODS if m.id == "kit-pop-demon-hunters")
    version = mod.version(root)
    addon = root / "dist" / f"{mod.package}-Takedown-{version}.mcaddon"
    addon.parent.mkdir(exist_ok=True)
    # Stage both packs privately. Preserve the existing item, event and pack IDs.
    with TemporaryDirectory() as tmp:
        stage = Path(tmp)
        bp = shutil.copytree(mod.pack_dir(root, "bp"), stage / "bp")
        rp = shutil.copytree(mod.pack_dir(root, "rp"), stage / "rp")
        duration = encode(source, rp / "sounds/kitpop/encore.ogg")
        item = bp / "items/encore.json"
        data = json.loads(item.read_text())
        data["minecraft:item"]["components"]["minecraft:record"]["duration"] = duration
        item.write_text(json.dumps(data, indent=2) + "\n")
        lang = rp / "texts/en_US.lang"
        labels = lang.read_text().replace("Music Disc - Encore", "Music Disc - Takedown")
        lang.write_text(labels.replace("Kit-Pop - Encore", "HUNTR/X - Takedown"))

        packs = []
        for directory in (bp, rp):
            pack = stage / f"{mod.package}-{directory.name.upper()}-{version}.mcpack"
            write_pack(pack, directory)
            packs.append(pack)
        write_zip(addon, ((pack, pack.name) for pack in packs))
    return addon


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    print("Built", build_takedown(parser.parse_args().recording))
