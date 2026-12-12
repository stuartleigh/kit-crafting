"""Build Huggy's texture for the long-limbed plush model shared with Kissy."""
from PIL import Image, ImageDraw

from generate_kissy_missy import COLORS, RP, plush_atlas


def texture():
    atlas = plush_atlas({**COLORS, "fur": "#366ecc", "rose": "#2854a4", "fluff": "#558fea",
                         "ribbon": "#74cee8", "knot": "#429bbd"})
    face = Image.new("RGB", (64, 40))
    fur = atlas.crop((0, 0, 32, 32))
    for x in (0, 32):
        for y in (0, 32):
            face.paste(fur, (x, y))
    draw = ImageDraw.Draw(face)
    for x in (21, 42):
        draw.ellipse((x-6, 2, x+6, 17), fill="#e2e6db")
        draw.ellipse((x-5, 4, x+5, 16), fill="#171a29")
        draw.rectangle((x-3, 5, x-1, 7), fill="#ffffff")
    # A thick red rim and two staggered rows of teeth read even at egg-preview scale.
    draw.polygon([(2,18),(6,15),(17,19),(30,22),(39,21),(56,15),(61,17),
                  (57,25),(47,33),(36,38),(27,38),(15,33),(6,25)], fill="#ce3449")
    draw.polygon([(6,19),(17,22),(30,25),(42,24),(57,19),(50,27),
                  (40,32),(32,35),(22,32),(13,27)], fill="#331b2c")
    for x, y in [(9,20),(15,22),(22,24),(29,25),(36,25),(43,23),(50,21)]:
        draw.polygon([(x,y),(x+4,y),(x+2,y+4)], fill="#fff0ce")
    for x, y in [(16,29),(23,32),(31,34),(38,32),(45,29)]:
        draw.polygon([(x-2,y),(x+2,y),(x,y-3)], fill="#efdbb8")
    atlas.paste(face, (0,72))
    atlas.save(RP / "textures/entity/huggy_wuggy.png")


if __name__ == "__main__":
    texture()
