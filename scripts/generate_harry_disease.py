# /// script
# dependencies = ["pillow"]
# ///
"""Draw original 32-pixel inventory sprites and the download preview."""
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
COLORS = {
    ".": "00000000", "k": "130f26", "s": "bc620e", "b": "673441",
    "c": "ae5e3d", "o": "e79348", "g": "ffce65", "y": "fff3b2",
    "1": "182443", "2": "233c62", "3": "295983", "4": "338599",
    "5": "59bdb7", "6": "8ceada", "7": "d2fff4", "w": "ffffff",
    "a": "e29212", "p": "ffbf1c", "v": "ffdc48", "l": "ffef86", "i": "fff9cf",
    "r": "2b1c3c",
}

SPRITES = {
    "elder_wand": """
..........................6
....................g.....7
.........................676
.................6......67w76
......................677www776
.....................cb.67w76
....................ygc..676
...................gob....7..g
.............g....gcb.....6
.................ocb..7
................ycb
...............gcb.......6
..............ocb..g
............ggcb
...........yoccb
...........gobb
..........ocbr
........ygcb
.......gocb.....6
......ygbbyc
.....ygc67gb
.....ocb56b
....gcbbrb
...yobrr
...gcbg
..ycbg
..ocb
.gcbg
.ygo
""",
    "cloak_of_invisibility": """
...........55555
.........566766654
........56766555543
.......5765433455543
......57532112344543
.....56521kkk1234543
.....6521kkkkk123544
.....651kkkkkkk12343
.....541kkkkkkkk1233
.....456521kkk123454
......23456ygy5432334
.....565322g7g23345543
....5653345bgb453234543
....6533453k13455323443
...56534531kk1345432343
...65334531kk12345332343
...5434531kkkk12345322343
..56534531k11k123445322343
..6534531k1221k12345432233
..5434531k1221k123345432233
.56534531k12321k123345532233
.65345421k123321k123445543223
.5434531k1233321k123344555433
56534321k12334321k123344566554
6543321k1233443321k12333445566
543321k112333443321k122233344
43321k11223334433321kk11222
321k...1112223332221
............11111
""",
    "resurrection_stone": """
...........6
.....g.....7...........g
..........676
.........67w76....6
..........676
...........7
........ppvvlvvpp
......pvlliiiillvvp
.....vlivvpppppvvvlp
....vllvpaasssaapvvlp
...vlvpaassspssssapvlp
..vlvpaassspvpssssapvvp
..lvpaassspvlvpssssaapp
.vlppaassspvivpssssaapvp
.vvpaassspvliivpssssaavp
.vppaaspvvliiilvvpssaapp
.vpaapvlliiwwwiillvpaapp
.paaasspvvliiilvvpssaaap
.paassssspvliivpssssaaap
.aassssssspvivpssssssaap
..passsssspvlvpsssssaaa
..apasasssspvpsssssaapa
...apaassssspsssssaapa
....avpaasssssssaapvp
.....apvvpaaaaapvvpa
.......aapvvvvvpaa
..........aaaaa
""",
}


def sprite(name, rows):
    lines = rows.strip().splitlines()
    left, top = (32 - max(map(len, lines))) // 2, (32 - len(lines)) // 2
    cells = {(left + x, top + y): c for y, row in enumerate(lines)
             for x, c in enumerate(row) if c != "."}
    img = Image.new("RGBA", (32, 32))
    draw = ImageDraw.Draw(img)
    if name == "cloak_of_invisibility":
        for x, y in [(7, 16), (21, 19), (5, 24), (17, 25), (25, 24)]:
            cells[x, y] = "7"
            for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                cells[x + dx, y + dy] = "5"
    for (x, y), color in cells.items():
        if color not in "67w" or name == "cloak_of_invisibility":
            draw.line((x - 1, y, x + 1, y), "#" + COLORS["k"])
            draw.line((x, y - 1, x, y + 1), "#" + COLORS["k"])
    for xy, color in cells.items():
        draw.point(xy, "#" + COLORS[color])
    return img


def generate():
    banner = Image.new("RGB", (120, 42), "#17132e")
    draw = ImageDraw.Draw(banner)
    for i, (name, rows) in enumerate(SPRITES.items()):
        icon = sprite(name, rows)
        icon.save(ROOT / f"harry_disease_rp/textures/items/harry_disease_{name}.png")
        x = 20 + 40 * i
        for radius, color in [(19, "#231b3d"), (16, "#32254f"), (13, "#422d61")]:
            draw.ellipse((x - radius, 21 - radius, x + radius, 21 + radius), color)
        banner.paste(icon, (x - 16, 5), icon)
    banner.resize((840, 294), Image.Resampling.NEAREST).save(ROOT / "site/harry-disease.png")


if __name__ == "__main__":
    generate()
