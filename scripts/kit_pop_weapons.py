"""Hunter weapon sprites. The 64px canvas puts each grip at the bottom left
for Minecraft's diagonal hand_equipped item pose.
"""

from PIL import Image, ImageColor, ImageDraw, ImageFont

INK, BRONZE, AMBER, GOLD, SUN = "#301738", "#8c4053", "#db762e", "#ffbd43", "#ffed88"
WHITE, ICE, BLUE, LILAC, PLUM = "#fffaff", "#98faff", "#4b9ffb", "#c3adff", "#8448ce"
PINK, ROSE = "#ff98ee", "#f552d9"


def mix(a, b, amount):
    amount = min(1, max(0, amount))
    return tuple(round(x + (y - x) * amount) for x, y in zip(ImageColor.getrgb(a), ImageColor.getrgb(b)))


class Sprite:
    def __init__(self):
        self.image = Image.new("RGBA", (64, 64))
        self.pen = ImageDraw.Draw(self.image)

    def facet(self, points, start, end, base, tip):
        """Shade one crystal face along the blade, even on the two angled knives."""
        mask = Image.new("1", self.image.size)
        ImageDraw.Draw(mask).polygon(points, 1)
        dx, dy = tip[0] - base[0], tip[1] - base[1]
        x0, y0, x1, y1 = mask.getbbox()
        for x in range(x0, x1):
            for y in range(y0, y1):
                if mask.getpixel((x, y)):
                    t = ((x - base[0]) * dx + (y - base[1]) * dy) / (dx * dx + dy * dy)
                    self.image.putpixel((x, y), (*mix(start, end, t), 255))

    def band(self, x, width, colors):
        # Cross-section perpendicular to the shaft. Fill diagonal half-steps too.
        for offset, color in enumerate(colors):
            u, v = x + offset, 63 - x - offset
            self.pen.line((u - width, v - width, u + width, v + width), color, 2)

    def glint(self, x, y, span=3):
        self.pen.line((x - span + 1, y, x + span - 1, y), WHITE)
        self.pen.line((x, y - span, x, y + span), WHITE)
        self.pen.rectangle((x - 1, y - 1, x + 1, y + 1), WHITE)

    def finish(self):
        # One crisp dark border keeps the pale blades legible on light slots.
        out = Image.new("RGBA", self.image.size)
        for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out.paste(INK, (u, v, u + 64, v + 64), self.image)
        out.alpha_composite(self.image)
        x0, y0, x1, y1 = out.getbbox()
        assert x0 > 0 and y0 > 0 and x1 < 64 and y1 < 64, out.getbbox()
        return out


def zoey():
    s = Sprite()
    p = s.pen
    # A single gold tassel hangs from the three looped handles.
    p.polygon([(14, 46), (15, 51), (12, 60), (4, 57), (5, 53)], BRONZE)
    p.polygon([(14, 46), (12, 54), (10, 59), (3, 56), (7, 51)], GOLD)
    p.line([(13, 48), (8, 53), (6, 57)], SUN, 2)
    p.line([(14, 49), (11, 56), (10, 58)], AMBER)
    p.line([(16, 47), (14, 57), (12, 60)], GOLD, 2)
    for x, y in ((13, 47), (17, 43)):
        p.ellipse((x - 3, y - 3, x + 3, y + 3), AMBER, SUN)
        p.ellipse((x - 1, y - 1, x + 1, y + 1), INK)
    for x, y in [(20, 36), (27, 43), (23, 40)]:
        p.line([(16, 47), (x, y)], PLUM, 5)
        p.line([(16, 46), (x, y)], LILAC, 2)

    # Each blade has its own ridge, reflecting pink near the hilt and
    # turquoise on the cutting edge. Keep air between the three points.
    for base, left, right, tip, ridge in [
        ((19, 39), (14, 28), (23, 26), (23, 3), (19, 29)),
        ((24, 44), (37, 40), (35, 49), (60, 40), (34, 44)),
        ((21, 42), (26, 28), (35, 37), (52, 11), (31, 32)),
    ]:
        s.facet([base, left, tip, right], ROSE, ICE, base, tip)
        s.facet([base, left, tip, ridge], ROSE, "#ffe4fd", base, tip)
        s.facet([base, ridge, tip, right], PLUM, BLUE, base, tip)
        s.facet([ridge, tip, right], "#46d9ff", ICE, ridge, tip)
        p.line([left, tip], WHITE, 2)
        p.line([tip, right], ICE, 2)
        p.line([left, ridge, right], PINK, 2)
        p.line([base, ridge, tip], WHITE)
        p.line([base, right], ROSE)
    s.band(15, 2, [BRONZE, GOLD, SUN, AMBER])
    s.glint(28, 27, 4)
    s.glint(19, 12, 4)
    return s.finish()


def rumi():
    s = Sprite()
    p = s.pen
    # Straight double-edged blade, with a hot pink heel fading into ice.
    root, tip = (20, 43), (60, 3)
    left, right = (16, 39), (24, 47)
    s.facet([left, (54, 4), tip, (59, 9), right], ROSE, BLUE, root, tip)
    s.facet([left, (54, 4), tip, root], ROSE, "#5bf5ff", root, (48, 15))
    s.facet([root, tip, (59, 9), right], PINK, "#5ccaff", (23, 40), (52, 11))
    s.facet([root, tip, (21, 45)], PLUM, BLUE, root, tip)
    p.line([left, (54, 4), tip], WHITE, 2)
    p.line([right, (59, 9), tip], WHITE, 2)
    p.line([root, tip], WHITE)
    for x in [25, 32, 39, 46]:
        y = 63 - x
        p.line([(x - 2, y - 1), (x + 1, y - 2), (x + 2, y + 1)], WHITE)
    # White grip, ribbed gold wrap and a flared bell guard.
    p.line([(4, 59), (20, 43)], BRONZE, 7)
    p.line([(4, 58), (19, 43)], LILAC, 5)
    p.line([(4, 57), (18, 43)], WHITE, 2)
    s.band(5, 2, [BRONZE, SUN, GOLD])
    s.band(10, 2, [BRONZE, GOLD, AMBER, SUN, GOLD])
    p.line([(9, 51), (14, 46)], SUN)
    p.polygon([(11, 36), (20, 39), (27, 46), (27, 52), (21, 49), (14, 42)], BRONZE)
    p.polygon([(11, 36), (19, 39), (25, 45), (27, 52), (14, 41)], GOLD)
    p.line([(12, 37), (19, 40), (24, 45)], SUN, 2)
    p.line([(14, 41), (24, 51)], AMBER, 2)
    p.polygon([(15, 41), (19, 40), (23, 44), (22, 48), (18, 47), (15, 44)], BRONZE)
    p.polygon([(16, 42), (19, 41), (22, 44), (21, 47), (17, 46)], GOLD)
    p.line([(17, 43), (19, 42), (21, 44)], SUN, 2)
    s.glint(16, 39, 5)
    s.glint(43, 15, 4)
    return s.finish()


def mira():
    s = Sprite()
    p = s.pen
    # The ring finial, two glass sections and fluted gold grip all share
    # one axis. A swept crescent completes the end outside the reference.
    p.line([(6, 57), (43, 20)], BRONZE, 6)
    p.line([(6, 56), (43, 19)], GOLD, 4)
    p.line([(7, 54), (42, 19)], SUN)
    for x, y in [(9, 19), (30, 40)]:
        p.line([(x, 63 - x), (y, 63 - y)], PLUM, 6)
        p.line([(x, 62 - x), (y, 62 - y)], LILAC, 4)
        p.line([(x, 61 - x), (y, 61 - y)], WHITE, 2)
        p.line([(x, 63 - x), (y, 63 - y)], ICE)
    for x in [7, 18, 27, 38]:
        s.band(x, 3, [BRONZE, GOLD, SUN, AMBER])
    for x in (22, 25):
        s.band(x, 2, [BRONZE, GOLD])
    p.polygon([(2, 61), (3, 54), (6, 52), (11, 57), (9, 60)], SUN)
    p.ellipse((3, 53, 10, 60), GOLD, WHITE)
    p.ellipse((5, 55, 8, 58), INK, AMBER)
    # A broad curved cutting edge and an inset purple bevel.
    heel, tip = (39, 24), (60, 3)
    rim = [tip, (60, 12), (58, 18), (54, 24), (48, 28), (40, 30), (34, 30)]
    s.facet([(33, 14), (41, 16), (49, 13), *rim, heel], ROSE, ICE, heel, tip)
    s.facet([heel, (46, 19), (54, 14), tip, (58, 16), (52, 23), (42, 27)], PLUM, BLUE, heel, tip)
    s.facet([heel, (43, 17), (51, 13), tip, (51, 17)], PINK, WHITE, heel, tip)
    s.facet([(34, 30), (46, 24), (54, 19), tip, *rim[1:]], LILAC, ICE, heel, tip)
    p.line(rim, WHITE, 2)
    p.line([(35, 29), (47, 24), (54, 19), tip], ICE, 2)
    p.line([(34, 15), (42, 17), (50, 14), tip], WHITE)
    p.line([(38, 20), (45, 19), (52, 15)], SUN, 2)
    p.polygon([(33, 14), (40, 17), (45, 23), (44, 30), (41, 25), (36, 21)], BRONZE)
    p.line([(33, 14), (39, 17), (43, 22), (44, 28)], GOLD, 3)
    p.line([(34, 14), (40, 18), (43, 24)], SUN)
    p.polygon([(37, 19), (40, 19), (43, 22), (42, 25), (39, 25), (36, 22)], AMBER)
    p.polygon([(37, 21), (39, 19), (42, 22), (40, 24)], SUN)
    s.glint(40, 21, 4)
    s.glint(53, 10, 4)
    # Mirror across the shaft (x + y = 63). The curved edge leads the swing
    # while the grip stays bottom-left in Minecraft's hand_equipped pose.
    return s.finish().transpose(Image.Transpose.TRANSVERSE)


def showcase(weapons, hunters):
    """Pair each inventory sprite with its owner."""
    canvas = Image.new("RGB", (1170, 390))
    pen = ImageDraw.Draw(canvas)
    for y in range(canvas.height):
        pen.line((0, y, canvas.width, y), mix("#271654", "#100c25", y / canvas.height))
    font = ImageFont.load_default(size=25)
    for i, ((label, weapon), hunter) in enumerate(zip(weapons.items(), hunters, strict=True)):
        x = 390 * i
        for item, scale, dx, dy in [(hunter, 5, 30, 123), (weapon, 4, 106, 35)]:
            sprite = item.resize((item.width * scale, item.height * scale), Image.Resampling.NEAREST)
            canvas.paste(sprite, (x + dx, dy), sprite)
        accent = ["#ff9be9", "#8deeff", "#ffcc74"][i]
        pen.line((x + 32, 310, x + 358, 310), accent, 2)
        pen.text((x + 195, 350), label, font=font, anchor="mm", fill=WHITE)
    return canvas
