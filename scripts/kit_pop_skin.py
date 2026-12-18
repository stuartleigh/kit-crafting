"""Minecraft player UV layout and cuboid previews shared by both groups."""

from PIL import Image, ImageColor


# A classic 64x64 skin has independent left and right limbs and an overlay
# at each position. Build all six faces, including shoulders and boot soles.
def face_map(x, y, w, h, d):
    return [
        (x + d, y, w, d),
        (x + d + w, y, w, d),
        (x, y + d, d, h),
        (x + d, y + d, w, h),
        (x + d + w, y + d, d, h),
        (x + 2 * d + w, y + d, w, h),
    ]


# Unit dimensions and texture origins for either player model.
# Centre (x, y), size (w, h, d), base and outer UV origins.
def player_parts(arm):
    return [
        ((-2, 26), (4, 12, 4), (0, 16), (0, 32)),
        ((2, 26), (4, 12, 4), (16, 48), (0, 48)),
        ((-4 - arm / 2, 14), (arm, 12, 4), (40, 16), (40, 32)),
        ((4 + arm / 2, 14), (arm, 12, 4), (32, 48), (48, 48)),
        ((0, 14), (8, 12, 4), (16, 16), (16, 32)),
        ((0, 4), (8, 8, 8), (0, 0), (32, 0)),
    ]


SLIM = player_parts(3)
CLASSIC = player_parts(4)


def skin_canvas(colors):
    """Draw rows of palette symbols on the player texture. Dots on raised layers are transparent."""
    pic = Image.new("RGBA", (64, 64))

    def pixel(x, y, symbol, shade=1):
        color = ImageColor.getrgb("#" + colors[symbol])
        pic.putpixel((x, y), tuple(min(255, round(c * shade)) for c in color) + (255,))

    def tile(x, y, rows, raised=False, shade=1):
        for j, row in enumerate(rows.split()):
            for i, symbol in enumerate(row):
                if symbol != "." or not raised:
                    pixel(x + i, y + j, symbol, shade)

    def wrap(x, y, w, h, d, sides, raised=False):
        assert len(sides) == h
        faces = face_map(x, y, w, h, d)
        for (u, v, width, height), light in zip(faces, (1.08, 0.78, 0.91, 1, 0.86, 0.95)):
            for j in range(height):
                symbol = sides[0 if v == y and u == x + d else -1 if v == y else j]
                if not raised or symbol != ".":
                    for i in range(width):
                        pixel(u + i, v + j, symbol, light * (1 if i else 0.96))

    return pic, tile, wrap


def checked_skin(pic, name, parts):
    for _, size, origin, _ in parts:
        for x, y, w, h in face_map(*origin, *size):
            assert pic.crop((x, y, x + w, y + h)).getchannel("A").getextrema() == (255, 255), name
    return pic


def front_view(pic, parts):
    view = Image.new("RGBA", (16, 32))
    for (cx, cy), size, *origins in parts:
        for u, v in origins:
            x, y, w, h = face_map(u, v, *size)[3]
            view.alpha_composite(pic.crop((x, y, x + w, y + h)), (int(8 + cx - w / 2), cy - h // 2))
    return view


def lineup(skins, parts, *, show_back=True):
    """Render the actual front and rear texture layers on player cuboids."""
    import math
    from PIL import ImageDraw

    spacing = 416 if show_back else 236
    width, height = spacing * len(skins), 456
    canvas = Image.new("RGB", (width * 2, height * 2))
    draw = ImageDraw.Draw(canvas)
    for y in range(height * 2):
        t = y / (height * 2)
        draw.line((0, y, width * 2, y), (int(22 + 45 * t), int(17 + 19 * t), int(56 + 68 * t)))
    for i, skin in enumerate(skins):
        for back in (False, True) if show_back else (False,):
            angle = math.radians(195 if back else -16)
            s, c = math.sin(angle), math.cos(angle)
            scale = 2 * (9 if back else 12)
            cx = 2 * (spacing * i + (316 if back else 120))
            floor = 2 * 420
            draw.ellipse(
                (cx - scale * 7, floor - scale * 1.6, cx + scale * 7, floor + scale * 1.6), fill="#20153f"
            )

            def project(x, y, z):
                return (
                    round(cx + scale * (x * c - z * s)),
                    round(floor + scale * ((y - 32) * 0.99 - 0.14 * (z * c + x * s))),
                )

            # Draw far limbs first. The outer layer is raised by 1/4 pixel
            # on clothing and by 1/2 pixel on the head.
            for (x, y), size, *origins in sorted(
                parts, key=lambda part: (part[0][1], part[0][0] * s), reverse=True
            ):
                w, h, d = size
                for layer, (u, v) in enumerate(origins):
                    expand = (0.5 if h == 8 else 0.25) * layer
                    a, b, e = w / 2 + expand, h / 2 + expand, d / 2 + expand
                    faces = face_map(u, v, *size)
                    for index, light in [(0, 1.1), (2 if s > 0 else 4, 0.76), (3 if c > 0 else 5, 1)]:
                        fx, fy, fw, fh = faces[index]

                        def corner(i, j):
                            p, q = 2 * i / fw - 1, 2 * j / fh - 1
                            if index == 0:
                                return project(x + a * p, y - b, -e * q)
                            if index in (2, 4):
                                sign = 1 if index == 4 else -1
                                return project(x + sign * a, y + b * q, sign * e * p)
                            sign = 1 if index == 3 else -1
                            return project(x + sign * a * p, y + b * q, -sign * e)

                        for j in range(fh):
                            for k in range(fw):
                                r, g, blue, alpha = skin.getpixel((fx + k, fy + j))
                                if alpha:
                                    draw.polygon(
                                        [
                                            corner(k, j),
                                            corner(k + 1, j),
                                            corner(k + 1, j + 1),
                                            corner(k, j + 1),
                                        ],
                                        tuple(min(255, round(ch * light)) for ch in (r, g, blue)),
                                    )
    return canvas.resize((width, height), Image.Resampling.LANCZOS)
