"""Saja Boys stage outfits, in left-to-right reference order, for classic Bedrock players."""

from kit_pop_skin import CLASSIC, checked_skin, skin_canvas

SAJA = ("romance", "baby_saja", "jinu", "abby", "mystery")

# Hair tones (0-4), brow, iris, skin and shadow. Dots denote skin on the
# base and open space on the raised layer.
PORTRAITS = {
    "romance": "642948 953e65 c86891 e694b2 ffcfd3 9b5150 694044 ffc4a1 e5917f",
    "baby_saja": "173959 245d77 43869a 70c1c8 a5e8df 53435a 274563 ffc8ab e59a8d",
    "jinu": "0d0c1c 191927 2b2835 474251 726174 563034 392331 f7ba96 da8977",
    "abby": "4b1435 821b4a b52655 e34169 f98a89 863849 623042 f9bc98 df8774",
    "mystery": "302f53 555881 868ab4 a8b0d7 d6dcf7 603a46 373051 eead86 cf795e",
}
COLORS = {
    "k": "1f1931",
    "w": "fffaf3",
    "l": "bd6264",
    "g": "cd8429",
    "y": "f8ca44",
    "Y": "ffeb80",
    "p": "e83e83",
    "P": "fa89bc",
    "b": "a03272",
    "h": "ffb2d8",
    "t": "143b51",
    "T": "16958c",
    "a": "36c8b2",
    "A": "82e5c6",
    "R": "ec404d",
    "r": "af2849",
    "F": "ff786c",
    "v": "533693",
    "V": "8659cb",
    "u": "bd85e6",
    "i": "37327b",
    "c": "dee4ed",
    "C": "adbfd0",
    "x": "8794ae",
    "d": "254576",
    "D": "3c73ab",
    "B": "6095cb",
    "e": "8dbae3",
    "E": "c5dff5",
}

# Base face, outer hair, side profile, rear and crown.
HEAD = {
    "romance": (
        "21211212 21;;;;12 1;....;1 1::..::1 1kk..kk1 1w*..*w1 1;.ll.;1 1;....;1",
        "23412343 342..243 32....23 31....13 2......2 2......2 1......1 2.......",
        "23123222 32232123 21322132 12321212 2121;;12 1231;.11 2121;;.2 121100;1",
        "22122122 13233231 22121222 31232132 22123212 11212221 21211112 12121121",
        "23322323 32122132 21311312 34211243 23211232 32122123 43211234 32100123",
    ),
    "baby_saja": (
        "yyyYYYYy 22123212 21212321 12121212 0kk10kk0 ;w*..*w; .;.ll.;. ;;....;;",
        "YYyYyYYy yyyYYYYy 24332343 32123212 2..11..1 ........ ........ ........",
        "YYYYyyyy yyyyyyyY gggg1232 12221321 2121;;21 1110;.11 1010;;.. 000;;;;.",
        "yyYYYYyy yyyyyyyy ggyyyggg 23321223 32123212 21212121 10111101 00011000",
        "gyyyyyyg yyYyyYyy yYYyYYyY yYYYYYYY yyYyYYyy YyyyyyYy yyyyyyyy yyyYYYYy",
    ),
    "jinu": (
        "12100112 212;;112 11;..;11 1::..::1 0kk..kk0 .w*..*w. .;.ll.;. ;;....;;",
        "12310232 231..123 12....12 1......2 .......1 ........ ........ ........",
        "12112221 21211223 12322112 11121121 0101;;01 1000;.00 0100;;.. 000;;;;.",
        "11122111 21211212 12122321 11121121 11011101 00010100 00100000 000;;000",
        "11212211 12221121 21121112 13210231 22100122 31200123 23101231 12100112",
    ),
    "abby": (
        "yYYyygg1 yyy12123 y21;;;12 y::..::1 1kk..kk0 .w*..*w. .;.ll.;. ;;....;;",
        "YYyyy213 yyY23132 yg.21..2 g..1.... ........ ........ ........ ........",
        "yyyYYYYy yyYYyyyy yyyyygyg ggyggg11 1011;;21 0100;.01 0010;;.. 000;;;;.",
        "yYYYYYyy Yyyyyyyy yyyyyyyg yygyggg1 gg111121 12121210 10011100 000;;000",
        "yyyyyyyy yyyyyyyg yYYyyygy yyYYygyy yYYYYgyg yyYYyg12 Yyyyg231 yyyg1232",
    ),
    "mystery": (
        "23233232 31232133 23233223 22312232 12121221 110;;011 1;.ll.;1 ;;....;;",
        "34432343 42334234 32323123 23123231 31232132 21....21 1......1 ........",
        "32323332 23231323 12322132 21232123 13121312 1121;;12 0121;;.1 0010;;;.",
        "32233223 21323232 12321231 23213122 13221213 21312122 10121211 01011010",
        "23232332 32312323 23221322 23432342 32234323 23421342 34323233 42332343",
    ),
}

# Horizontal bands run across the full torso. Front and back patterns
# replace those faces. The last panel adds lapels, necklaces and hems.
SHIRTS = {
    "romance": (
        "YyyyyyyyyygD",
        "YY;..;YY Yy....yY yY;..;Yy yyY;;Yyy yyyYYyyy YyygyyyY yyyYyyyy yyygyyyy YyyYyyyY gyygyyyg gggggggg DDBCCBDD",
        "yyyyyyyy YYYYYYYY yyyyyyyy yyYyyYyy yyyyyyyy YyyyyyyY yyyyyyyy yyyyyyyy YyyyyyyY gyyyyyyg gggggggg DDBDDBDD",
        ".2....2. .1C..C1. .2.BB.1. .1.EB.2. .2....1. .1...... ........ ........ ........ ........ ........ ...wc...",
    ),
    "baby_saja": (
        "eBpppppppbbB",
        "BeeeBeeB pBeeeBBp ppBDBBpp pppbpppp pPppbpPp PVPpbPVP pPpVbPPp ppVuVbpp pPpVbpPp PpPpbPpP bbbbbbbb eBBDDBBe",
        "BeeeeeBB pBBBBBBp pppppppp pPppppPp PVPppPVP pPpPPpPp ppPVVPpp pPpPPpPp PVPppPVP pPppppPp bbbbbbbb BBBBBBBB",
        "eB....Be .eB..Be. ..B..B.. ...DD... ........ ........ ........ ........ ........ ........ .p.pp.p. ........",
    ),
    "jinu": (
        "cwwCwwCwwCcP",
        "wc;..;cw ww;..;ww cwPhhPwc CccPPccC wwPhhPww wcwPPwcw CccPPccC wcwwwwcw wcwwwwcw CccccccC wcwccwcw pPpccpPp",
        "ccwwwwcc wcwwwwcw wcwwwwcw CccccccC wcwwwwcw wcwwwwcw CccccccC wcwwwwcw wcwwwwcw CccccccC wcwwwwcw PpPppPpP",
        ".C....C. .wC..Cw. .cw..wc. ..w..w.. ..c..c.. ...ww... ...c.... ...C.... ........ ...x.... ........ .B.wc.B.",
    ),
    "abby": (
        "aTTTTTaTTTgk",
        "aT;..;Ta TT;..;aR aTt..tRR aATT;RFy RTaTaARR RRTRTTaT FyRRRTTA RRRyRRAT TTRRRTaR aTTtTaRR TaTTTTyR kgkgkgkg",
        "aTTaaTTa TTtTaRRT aTaTRFyR RRATaRRT RyRTTtTa RRtTaATR TaTTaTRR aRRTTtRy RFyRTTaR aRRtATTa TTTTTTTT kgkgkgkg",
        "A.....Aa .AT..Ta. .aT..a.. ..A..R.. ........ ....g... ........ ........ ....g... ........ ........ ...Yg...",
    ),
    "mystery": (
        "gyyyVVVVVVvg",
        "vVyyyyVv VuyyyyuV VuyyyyuV VVuyyuVV VVuyyuVV VVVuuVVV VuVvvVuV VVuVVuvV vVVuuVVv vVVvvVVv vvvvvvvv yyyyyyyy",
        "vVuuuuvv VVVvvVVV vVVVVVVv VVVVVVVV VVVVVVVV vVVVVVVv VVVVVVVV VuVVVVuV vVuVVuvv vVVuuVVv vvvvvvvv yyyyyyyy",
        "..YyYy.. .u....u. .P....P. ..u..u.. ..P..P.. ...uu... ........ ........ ........ ........ VvVvVvVv ........",
    ),
}

# Both legs together, from belt to sole. Reverse the leg order on the rear.
JEANS = {
    "romance": (
        "EEEEEEEEEpyw",
        "eEEEeEEe EecEEceE EcEEeEcE EEEeeEEE pEpEEpEp pPpEEpPp EpEEEEpE EEeeEeEE eceeEece PBPPPPBP ywwyywwy cwwccwwc",
    ),
    "baby_saja": (
        "ivvvvvvvvVwp",
        "viivviiv vVviivVv vVviivVv vvviiVvv vVviivVv vVviikiv vvviiVvv vVviivVv ivviivvi VvuVvuvV wccwwccw pPPppPPp",
    ),
    "jinu": (
        "DDDDDDDDDDcw",
        "DDBddBDD BDDddDDB DBBDDBBD DeBDDBBD DBBDDBBD e;;eB;;e DeBDDDBD DBBDDBBD DBDddDBD BDBDDBDB cwwccwwc wwwwwwww",
    ),
    "abby": (
        "dDDDDDDDDePw",
        "dDDddDDd DDBddBDD DBBDDBBD DBBDDBBD DBBDDBBD DBBDDBBD DBBDDBBD DBBDDBBD DBDddDBD eBBeeBBe pwwppwwp cYYccYYc",
    ),
    "mystery": (
        "BBBBBBBBBBVy",
        "BeBddBBe BeBDDBBe BeBDDBBe BeBDDBBe BeBDDBBe e;;eDBBe BeBDDBBe BeBDDBBe BeBDDBBe DeBDDBeD VwwVVwwV yYYyyYYy",
    ),
}

SLEEVES = {
    "romance": ("Yyyyyyyyyg..", "........Yg.."),
    "baby_saja": ("Pppppppppb..", "........pb.."),
    "jinu": ("cwwCwwCc....", "......wc...."),
    "abby": ("aTTT;.......", "...a........"),
    "mystery": (";;....yyyyyg", "......Y...yg"),
}


def saja(name):
    palette = dict(zip("01234:*.;", PORTRAITS[name].split(), strict=True))
    pic, tile, wrap = skin_canvas({**COLORS, **palette})
    head, fringe, profile, back, crown = HEAD[name]
    bands, shirt, rear, detail = SHIRTS[name]
    denim, jeans = JEANS[name]
    for patterns, rows in ((HEAD[name], 8), ((shirt, rear, detail, jeans), 12)):
        for pattern in patterns:
            assert len(pattern.split()) == rows and all(len(row) == 8 for row in pattern.split()), name

    wrap(0, 0, 8, 8, 8, "22221100")
    tile(8, 8, head)
    tile(8, 0, crown)
    tile(24, 8, back)
    tile(40, 8, fringe, True)
    tile(16, 0, "00000000 00000000 00000000 00;;;;00 0;....;0 ;......; ;......; ;......;", shade=0.88)
    if name in ("baby_saja", "abby"):
        tile(40, 0, crown, True)
        tile(56, 8, " ".join(back.split()[:3]), True)
    if name == "romance":
        tile(56, 8, ".3..2.3. .21.313. .122.12. .2.31.3. 2.31.21. 3.12.12. 21.12.12 1.2..2.1", True)
    for x, flip in ((0, False), (16, True)):
        side = profile.split()
        if flip:
            side = [row[::-1] for row in side]
        tile(x, 8, " ".join(side), shade=0.91)
        if name in ("baby_saja", "abby"):
            tile(x + 32, 8, " ".join(side[:3]), True, 0.92)
        elif name in ("romance", "mystery"):
            hair = ["..23.12.", ".32.23.3", "21.32.23", "1.21..32", ".12...21", ".21....1", ".1......"]
            if flip:
                hair = [row[::-1] for row in hair]
            tile(x + 32, 8, " ".join(hair), True, 0.91)

    wrap(16, 16, 8, 12, 4, bands)
    tile(20, 20, shirt)
    tile(32, 20, rear)
    tile(20, 36, detail, True)
    if name == "romance":
        tile(32, 36, "12321232 .1212321 .21.212. .12..12. .1....1.", True)
    for i, (x, y, ox, oy) in enumerate(((40, 16, 40, 32), (32, 48, 48, 48))):
        base, trim = SLEEVES[name]
        wrap(x, y, 4, 12, 4, base)
        wrap(ox, oy, 4, 12, 4, trim, True)
        side = x + 8 * i
        if name == "abby":
            tile(x + 4, y + 4, ["aRRT RFyR aRRt TTaT", "aTtR TTAR TaTy aTTR"][i])
            tile(side, y + 4, "TTRT aRRR TRyR aRRT", shade=0.91)
            tile(x + 12, y + 4, "aTAT RRTa yRTT RRaT")
        elif name == "jinu":
            tile(x + 4, y + 4, "wcww wcww wcww CCCC wcww wcww")
            tile(side, y + 4, "cwwc cwwc cwwc CCCC cwwc cwwc", shade=0.9)
        elif name == "mystery":
            tile(ox + 4, oy + 4, ["uVVv Vvv. v...", "vVVu .vvV ...v"][i], True)
            tile(ox + 12, oy + 4, [".vVV ..vV ...v", "VVv. Vv.. v..."][i], True)
            tile(ox + 4, oy + 11, "yYyg yYyg yyyg", True)
        elif name == "baby_saja":
            tile(side, y + 4, "PppP pppp ppPp pPVP ppPp pppp ppPp pPVP ppPp", shade=0.9)
        else:
            tile(x + 4, y + 4, "YYyY yYyy yyyY yYyy yYyy yyyy yyyg yygy", shade=0.98)

    for i, (x, y, ox, oy) in enumerate(((0, 16, 0, 32), (16, 48, 0, 48))):
        wrap(x, y, 4, 12, 4, denim)
        tile(x + 4, y + 4, " ".join(r[4 * i : 4 * i + 4] for r in jeans.split()))
        seam = denim[0]
        stitch = {"romance": "c", "baby_saja": "i", "jinu": "d", "abby": "d", "mystery": "D"}[name]
        tile(x + 12, y + 4, f"{stitch * 4} {stitch}{seam * 2}{stitch} {seam}{stitch * 2}{seam}")
        tile(
            x + 8 * i, y + 4, " ".join(stitch + r * 3 if i else r * 3 + stitch for r in denim[:9]), shade=0.91
        )
        tile(
            ox + 4,
            oy + 14,
            {"romance": "ywwy", "baby_saja": "wccw", "jinu": "cwwc", "abby": "pwwp", "mystery": "VwwV"}[name],
            True,
        )
        if name == "mystery" and i == 1:
            tile(ox + 4, oy + 4, "..c. .c.x .xc. ...c", True)
    return checked_skin(pic, name, CLASSIC)
