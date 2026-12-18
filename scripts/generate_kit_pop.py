# /// script
# dependencies = ["pillow"]
# ///
"""Build Kit-Pop's player UV maps, emissive mob models, item sprites and lineup."""

import math
from pathlib import Path
from random import Random
from shutil import copyfile

from kit_pop_demons import build_demons
from kit_pop_gwi_ma import build_gwi_ma
from kit_pop_hunters import hunter
from kit_pop_saja import SAJA, saja
from kit_pop_skin import CLASSIC, SLIM, front_view, lineup
from kit_pop_weapons import mira, rumi, showcase, zoey
from PIL import Image, ImageColor, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RP = ROOT / "kit_pop_rp"
SKINS = ROOT / "kit_pop_skins"
rng = Random(149)
ink, night, violet, gold, white = "100e29", "242043", "6344bf", "ffbd53", "fff8e6"


def tint(color, brightness=1):
    return tuple(min(255, round(v * brightness)) for v in ImageColor.getrgb("#" + color))


def save(image, path):
    path.parent.mkdir(exist_ok=True, parents=True)
    image.save(path)


def encore():
    glow, shadow = "60fff3", "d3319a"
    pic = Image.new("RGBA", (32, 32))
    p = ImageDraw.Draw(pic)

    def line(a, b, c, width):
        p.line([a, b], tint(c), width)

    def gem(x, y):
        line((x - 2, y), (x + 2, y), white, 1)
        line((x, y - 2), (x, y + 2), white, 1)
        p.point((x, y), tint(glow))

    for radius, c in [
        (15, ink),
        (14, shadow),
        (13, night),
        (11, ink),
        (10, night),
        (8, ink),
        (7, glow),
        (6, shadow),
        (3, gold),
        (1, ink),
    ]:
        p.ellipse((15 - radius, 15 - radius, 15 + radius, 15 + radius), fill=tint(c))
    for a in (115, 295):
        for r in (10, 12, 13):
            p.arc((15 - r, 15 - r, 15 + r, 15 + r), a, a + 25, tint(violet if r != 12 else glow))
    gem(8, 8)
    gem(24, 21)
    return pic


def spawn_eggs():
    # Each shell has a distinct glyph so the eggs are recognizable in the hotbar.
    shell = (
        "      ####      ",
        "     #hbbc#     ",
        "    #hhbbbc#    ",
        "   #hhbbbbbc#   ",
        "   #hbbbbbbc#   ",
        "  #hbbbbbbbbc#  ",
        "  #bbbbbbbbbc#  ",
        " #hbbbbbbbbbbc# ",
        " #bbbbbbbbbbbc# ",
        " #bbbbbbbbbbbc# ",
        " #bbbbbbbbbbcc# ",
        " #cbbbbbbbbccc# ",
        "  #cbbbbbbccc#  ",
        "  #ccbbbccccc#  ",
        "   ##cccccc##   ",
        "     ######     ",
    )
    for name, base, accent, glyph in (
        ("gwi_ma", "6923b8", "ff48d3", ("*       *", "**     **", "*********", " *#*#*#* ", "  *****  ")),
        ("feedback", "862669", "ff89c3", (" **   ** ", "**** ****", "*********", "  *****  ", "    *    ")),
        ("static", "393b9f", "70fff1", ("    ***  ", "   ***   ", "  *****  ", "    **   ", "   **    ")),
        ("bass_drop", "622a8c", "ffbc48", ("    *    ", "   ***   ", "  *****  ", "   ***   ", "    *    ")),
    ):
        palette = {"#": tint(ink), "h": tint(base, 1.7), "b": tint(base), "c": tint(base, 0.6), "*": tint(accent)}
        egg = Image.new("RGBA", (16, 16))
        for art, dx, dy in ((shell, 0, 0), (glyph, 3, 6)):
            for y, row in enumerate(art, dy):
                for x, pixel in enumerate(row, dx):
                    if pixel != " ":
                        egg.putpixel((x, y), palette[pixel])
        egg.putpixel((6, 2), tint(white))
        save(egg, RP / "textures/items/kitpop" / f"{name}_egg.png")


def stage(w, h):
    image = Image.new("RGB", (w, h))
    p = ImageDraw.Draw(image)
    for y in range(h):
        a = math.sin(y / h * math.pi * 0.85) ** 3
        p.line((0, y, w, y), (int(21 + a * 69), int(12 + a * 17), int(56 + a * 84)))
    for i in range(w // 2):
        x, y = rng.randrange(w), rng.randrange(h)
        p.point((x, y), tint(rng.choice([violet, "a48bec", "da75fe"])))
    return image


if __name__ == "__main__":
    hunter_names = ("zoey", "rumi", "mira")
    hunters = [hunter(name) for name in hunter_names]
    for name, pic in zip(hunter_names, hunters):
        save(pic, SKINS / f"{name}.png")
    save(lineup(hunters, SLIM), ROOT / "artifacts/kit-pop-hunters.png")
    players = [front_view(pic, SLIM) for pic in hunters]

    boys = [saja(name) for name in SAJA]
    for name, pic in zip(SAJA, boys):
        save(pic, SKINS / f"{name}.png")
    save(lineup(boys, CLASSIC), ROOT / "artifacts/kit-pop-saja-boys-views.png")
    save(lineup(boys, CLASSIC, show_back=False), ROOT / "artifacts/kit-pop-saja-boys.png")
    players.extend(front_view(pic, CLASSIC) for pic in boys)

    mobs = build_demons(ROOT)
    boss = build_gwi_ma(ROOT).resize((122, 58), Image.Resampling.NEAREST)
    # Keep the stage on its original random sequence, after
    # eight classic skins, 14 demon swatches and seven boss swatches.
    for _ in range(8 * 1632 + 21 * 16 * 16):
        rng.random()
    # Retain saved item IDs while showing each Hunter's name in the inventory.
    items = {"star_knives": zoey(), "prism_sword": rumi(), "comet_glaive": mira(), "encore": encore()}
    for name, sprite in items.items():
        save(sprite, RP / "textures/items/kitpop" / f"{name}.png")
    spawn_eggs()
    labels = dict(
        line.split("=", 1) for line in (RP / "texts/en_US.lang").read_text().splitlines() if "=" in line
    )
    weapons = {labels[f"item.kitpop:{key}.name"]: pic for key, pic in items.items() if key != "encore"}
    save(showcase(weapons, players[:3]), ROOT / "artifacts/kit-pop-weapons.png")
    poster = stage(320, 108)
    p = ImageDraw.Draw(poster)
    for i in range(32):
        h = rng.randint(2, 29)
        p.rectangle((10 * i, 73 - h, 10 * i + 7, 73), tint("482684"))
    p.rectangle((0, 73, 319, 107), tint(ink))
    p.line((0, 73, 319, 73), tint("ff57b4"))
    for i, image in enumerate(players):
        x = 6 + 25 * i if i < 3 else 205 + 24 * (i - 3)
        poster.paste(image, (x, 41), image)
    poster.paste(boss, (74, -10), boss)
    for x, image in zip([87, 122, 157], mobs):
        poster.paste(image, (x, 73 - image.height), image)
    for i, image in enumerate(items.values()):
        image = image.resize((32, 32), Image.Resampling.NEAREST)
        poster.paste(image, (72 + 48 * i, 75), image)
    for i in range(14):
        for x in [9 + i * 4, 310 - i * 4]:
            h = rng.randint(2, 11)
            p.line((x, 91 - h, x, 91 + h), tint("46eadb" if x < 100 else "ff57b4"), 2)
    save(poster.resize((1600, 540), Image.Resampling.NEAREST), ROOT / "site/kit-pop.png")
    # The resource pack holds the 256px export of Kit's drawing (artifacts/kit-pop-pixel-art.png).
    for folder in [ROOT / "kit_pop_bp", SKINS]:
        copyfile(RP / "pack_icon.png", folder / "pack_icon.png")
