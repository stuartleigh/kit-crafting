"""Zoey, Rumi and Mira. Hand-authored 64x64 Minecraft slim skin layouts.

Each space-separated tile is one row of texels. In a raised layer, dots
leave the underlying skin visible. Front and rear maps use the viewer's left.
"""

from kit_pop_skin import SLIM, checked_skin, skin_canvas

# Hair from shadow to shine, brows, irises, complexion and blush.
HAIR = {
    "zoey": "110f27 211b3f 322b56 54447e 77659d a65563 57243b ffc3a7 e59086",
    "rumi": "37165c 562187 8033b6 af57de de95ff a44b68 682032 ffb895 e98785",
    "mira": "761439 a3174f d0265e f34676 ff8f9b c54861 4e1e42 ffb199 ed807d",
}
COLORS = dict(
    zip(
        "KwstlrpgGzZnxvBaATucCjJoOhHqfFD",
        (
            "170f29 fff7f6 ffd1b6 e38d76 ff6379 d31b45 ff78aa f9a725 ffe275 "
            "1e183d 352450 121c36 3c4971 925cff 539bff 104155 24768e 43acac 76e2c4 "
            "cecfec 898fb4 ffad0d ffda3b f58214 b94415 54132f 9e1f45 f29b28 "
            "502246 88234c 42315b"
        ).split(),
        strict=True,
    )
)

HEAD = {
    "zoey": (
        "11221211 12112121 1;;;;;;1 0::..::0 0KK..KK0 1w*..*w1 0;.ll.;0 ;......;",
        "12323121 23221312 10101011 1......2 1......1 1......1 0......0 .......0",
        "12221221 23123132 11211211 00222200 11011011 21000012 11100111 00111100",
        "........ ........ ........ .1....1. 342..243 211..112 120..021 .0....0.",
    ),
    "rumi": (
        "11233211 12122121 1;....;1 ;::..::; ;KK..KK; .w*..*w. .;.ll.;. ;......;",
        "23324332 12.32.21 1......1 0......0 ........ ........ ........ ........",
        "12233221 21233212 12122121 11233211 01233210 00211200 01122110 00122100",
        "..2342.. ..3221.. ...21... ..1232.. ..2321.. ...11... ..1322.. ..2231..",
    ),
    "mira": (
        "32211223 21;..;12 1;....;1 1::..::1 2KK..KK2 1w*..*w1 1;.ll.;1 1......1",
        "44322344 32....23 2......2 2......2 3......3 2......2 2......2 1......1",
        "33211233 22100122 11211211 02111120 20100102 21100112 31000013 21000012",
        "43....34 32....23 2G....G2 32....23 23....32 132..231 232..232 312..213",
    ),
}

# Front, back, raised front and raised back. Clothing continues around the
# sides. Hair is a separate shell across the nape, jacket and skirt.
BODY = {
    "zoey": (
        "a.KKKK.. Aa.Gg... aAa....; uTaAa.;a uTTTTAAa TTAAAaaa aAAaAAaA aaKaaaAA KKKKKKKK ;......; gGGggGGg zZzzzzZz",
        ".;KKKK.a ....ggaA ;....aAa a.;aAaAA AaAaaAAA aaAAaaAa aaaAAaaa AAAaAaaa KKKKKKKK ;......; gGGggGGg zZzzzzZz",
        "a......a .a...... ..a..... ...aA... .....aa. .......a ..aa.... .xKa.... ........ ........ .G....G. .g..GG..",
        "........ ........ ........ ........ ........ ........ ........ ........ ........ ........ ......G. ......g.",
    ),
    "rumi": (
        "jKccccKj jjKwwKAj jjKccKBT jjKwwKaa jjKwwKAB jjKwwKAj jjKccKjj ooK;;Koo KK;..;KK ;......; rrrrrrrr nnxnKnnn",
        "ojKccKjo jjJjjjjj jjjjjjjj jjjjjjjj jjjjjjjj jjjjjjjj jjjjjjjj oooooooo KKKKKKKK ;......; rrrrrrrr nnKnnKnn",
        ".K....K. .Kc..cAa rK.CC.BK wK.cw.aT rK....BA .K....a. .K....K. .C....C. .K....K. ........ .p..C... g...C...",
        "..1321.. ..2413.. ..1232.. ..3211.. ..1321.. ..2413.. ..1232.. ...3211. ...1321. ....2413 ....1232 ....1321",
    ),
    "mira": (
        "zzKCCKzz zZZZZZZz zpZppZpz zZpZZpZz zzBBBBzz zBvvvvBz BvZBBZvB vZBvvBZv KKKKKKKK ;......; GggggGGG jqjjqjjj",
        "zzKKKKzz zzzzzzzz zzZZZZzz zzzzzzzz zzzzzzzz zzzzzzzz zzzzzzzz zzzzzzzz KKKKKKKK ;......; GggggGGG jjqjjqjj",
        "..KwwK.. ........ .p..p.p. ..p..p.. ...B.... ..v..v.. .v....v. .B..v.B. ........ ........ C.....C. .C...Cg.",
        "231..132 321..123 213..312 231..132 312..213 221..122 132..231 231..132 321..123 21....12 12....21 2......2",
    ),
}

LEGS = {
    "zoey": (
        "ZggzzzgZ ggZzzzgG gZzzzgGg ZzzzgGgz zzzggZzz zgggZZzz gggZZzzZ ggZZzzZz gZzzzZzg ZzzzzzgZ KKKKKKKK zggzzggz",
        "ZgzzzzgZ ggZzzZgg ZggZZggZ zZggggZz zzZggZzz zzzZZzzz ZZzzzzZZ gZZzzZZg ZgZzzZgZ zzZzzZzz KKKKKKKK zggzzggz",
        "G....... gT...... G....... g....... ........ ........ ........ ........ ........ ........ ........ ........",
        "........ ........ ........ ........ ........ ........ ........ ........ ........ ........ ........ ........",
    ),
    "rumi": (
        "rnnxKnnr rxnnKxxr rnnnnnnr xnnnnnnx ;;;;;;;; ........ ........ ........ ........ KxrKKrxK KnrKKrnK KKrKKrKK",
        "rnnnnnnr rxxnnxxr rnnnnnnr xnnnnnnx ;;;;;;;; ........ ........ ........ ........ KxrKKrxK KnrKKrnK KKrKKrKK",
        "Gp...... pgp..... .p...... .l...... .p...... ........ ........ ........ ........ ........ ........ ........",
        ".....321 .....GG. .....32. .....21. ......1. ........ ........ ........ ........ ........ ........ ........",
    ),
    "mira": (
        "qjjjqjjj qjjjqjjj oqqqqqqo ;;;;;;;; .......K K.....KK zKK.KKzz zzzKzzzz hHHzzHHh hHHzzHHh zzzzzzzz KKKKKKKK",
        "qjjqjjjq jjjqjjjj oqqqqqqo ;;;;;;;; .......K K.....KK zKK.KKzz zzzKzzzz zzzzzzzz ZzzzzzzZ zzzzzzzz KKKKKKKK",
        "..CCC..h .......g .......p .......h .......r ........ ........ ........ ........ ........ ........ ........",
        "1......1 ........ ........ ........ ........ ........ ........ ........ ........ ........ ........ ........",
    ),
}

# Shoulder to wrist bands, raised cuffs, and asymmetric sleeve embroidery.
ARMS = {
    "zoey": (";.......gg..", ";........G..", "........GG..", ".........g.."),
    "rumi": ("Jjjjjjoojjg.", "Jjjjjjoojjg.", ".........Jg.", ".........Jg."),
    "mira": ("zZzzK;......", "zZzzK;......", "Z...K.......", "....K......K"),
}


def hunter(name):
    for tile_set, rows in ((HEAD, 8), (BODY, 12), (LEGS, 12)):
        for pattern in tile_set[name]:
            assert len(pattern.split()) == rows and all(len(row) == 8 for row in pattern.split()), name

    colors = {**COLORS, **dict(zip("01234:*.;", HAIR[name].split(), strict=True))}
    pic, tile, wrap = skin_canvas(colors)

    front, fringe, rear, crown = HEAD[name]
    wrap(0, 0, 8, 8, 8, "22111100")
    tile(8, 8, front)
    tile(40, 8, fringe, True)
    tile(24, 8, rear)
    tile(56, 8, crown, True)
    # Side locks, ears and jewellery. At the back, Zoey's buns wrap
    # around the corners. Mira's two tails fall separately over the tee.
    profile = {
        "zoey": "12321321 21012212 11121011 22110102 11111;;1 12101;.0 11210;.0 01000;;0",
        "rumi": "22123232 21212321 12121210 1121211; 11111;;. 01210;.. 01100;.. 0000;;;.",
        "mira": "34212343 23111232 2G012122 22101112 13210;;2 23110;.1 31210;.1 22110;;1",
    }[name]
    side_layer = {
        "zoey": "........ ........ ........ .11..... 2431...1 3121.G.1 1201.c.0 .00....0",
        "rumi": "..23321. .21..... 21...... ........ ........ ......c. ......w. ......B.",
        "mira": "43.....3 32.....2 2G.....2 32.....2 213....2 132...c2 231...p1 312...h1",
    }[name]
    for x, reverse in ((0, False), (16, True)):
        for offset, rows in ((0, profile), (32, side_layer)):
            if reverse:
                rows = " ".join(r[::-1] for r in rows.split())
            tile(x + offset, 8, rows, bool(offset), 0.94)
    crest = {
        "zoey": "11222111 12312221 23121232 21122112 11211221 12122121 21323121 12122111",
        "rumi": "11233211 12123121 21232112 12323221 21321212 12123221 11232111 21233212",
        "mira": "32111123 23211232 34322343 22322322 33211233 22111122 33211233 34322343",
    }[name]
    tile(8, 0, crest)
    if name == "rumi":
        tile(42, 0, "2331 1423 2311 1232 2421 1321 1243 2321", True)
    tile(16, 0, "00000000 00000000 00000000 00000000 00;;;;00 0;....;0 ;......; ;......;", shade=0.88)

    # Fill the sides before the front and back, including hidden faces.
    front, back, upper, lower = BODY[name]
    wrap(16, 16, 8, 12, 4, {"zoey": ";..aaAaaK;gz", "rumi": "jjjjjjjoK;rn", "mira": "zzzzzzzzK;Gj"}[name])
    for x, y, rows in [(20, 20, front), (32, 20, back), (20, 36, upper), (32, 36, lower)]:
        tile(x, y, rows, y == 36)

    for i, (x, y, ox, oy) in enumerate(((40, 16, 40, 32), (32, 48, 48, 48))):
        bands = ARMS[name]
        wrap(x, y, 3, 12, 4, bands[i])
        wrap(ox, oy, 3, 12, 4, bands[i + 2], True)
        if name == "rumi":
            tile(
                ox + 4,
                oy + 4,
                ["Jjj rrr cwc rrr jjj .o. ..o .J. .J.", "BTa aTA TBK BaA jjj .o. o.. .J. .J."][i],
                True,
            )
            tile(ox + (0 if i == 0 else 7), oy + 4, ["JJjj jjJo jjjj jjjj", "KKKK ABTB TaaA aBTB"][i], True)
        if name == "mira" and i == 0:
            tile(ox + 4, oy + 4, "CGC CxC C.C ..C", True)
        if name == "zoey":
            tile(ox + 4, oy + 4 + (9 if i else 8), "GgG", True)

    front, back, upper, lower = LEGS[name]
    for i, (x, y, ox, oy) in enumerate(((0, 16, 0, 32), (16, 48, 0, 48))):
        wrap(x, y, 4, 12, 4, {"zoey": "ZgggZZzzzzKz", "rumi": "rrrx;....KKK", "mira": "qjo;.KzzhhzK"}[name])
        for u, v, rows, side, raised in [
            (x + 4, y + 4, front, i, False),
            (x + 12, y + 4, back, 1 - i, False),
            (ox + 4, oy + 4, upper, i, True),
            (ox + 12, oy + 4, lower, 1 - i, True),
        ]:
            tile(u, v, " ".join(r[4 * side : 4 * side + 4] for r in rows.split()), raised)
    return checked_skin(pic, name, SLIM)
