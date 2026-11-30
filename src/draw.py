"""Drawing primitives: page canvas, cards, pixel text, ink text, icons."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import pixelfont
import text
import tokens

ROOT = Path(__file__).resolve().parent.parent
SS = 4                      # supersample factor for the rounded corners


def page(width, height):
    return Image.new("RGBA", (width, height), tokens.BG + (255,))


def _rounded(size, radius, fill, stroke, stroke_w):
    big = Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
    ImageDraw.Draw(big).rounded_rectangle(
        (0, 0, size[0] * SS - 1, size[1] * SS - 1),
        radius=radius * SS,
        fill=fill + (255,),
        outline=stroke + (255,),
        width=round(stroke_w * SS),
    )
    return big.resize(size, Image.LANCZOS)


def card(img, x, y, w, h, radius, stroke_w=tokens.CARD_STROKE_W):
    img.alpha_composite(_rounded((w, h), radius, tokens.CARD, tokens.CARD_STROKE, stroke_w),
                        (x, y))


def panel(img, x, y, w, h, radius, fill, stroke, stroke_w=1.0):
    img.alpha_composite(_rounded((w, h), radius, fill, stroke, stroke_w), (x, y))


def pixel_text(img, value, x, top, block, fill, tracking=None):
    d = ImageDraw.Draw(img)

    def px(bx, by, bw, bh, colour):
        d.rectangle((bx, by, bx + bw - 1, by + bh - 1), fill=colour + (255,))

    return pixelfont.draw(px, value, x, top, block, fill, tracking)


def put_text(img, value, x, ink_top, font_key, size, fill, tracking=0.0, right=None):
    """Place text by its ink box so measured tops line up exactly."""
    piece = text.ink(value, font_key, size, fill, tracking)
    if piece is None:
        return 0
    left = right - piece.width if right is not None else x
    img.alpha_composite(piece, (round(left), round(ink_top)))
    return piece.width


def dashed(img, y, x0, x1, dash, gap, colour=tokens.RULE):
    d = ImageDraw.Draw(img)
    x = x0
    while x + dash <= x1:
        d.rectangle((x, y, x + dash - 1, y), fill=colour + (255,))
        x += dash + gap


STAR = (
    "......#.....",
    ".....##.....",
    ".....###....",
    ".....###....",
    "############",
    "############",
    "..#########.",
    "...#######..",
    "...#######..",
    "...#######..",
    "...##...###.",
    "..##.....##.",
)


def star(size):
    """The reference star bitmap, scaled to `size` square."""
    cells = len(STAR)
    scale = max(1, size // cells)
    img = Image.new("RGBA", (cells * scale, cells * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for row, line in enumerate(STAR):
        for col, cell in enumerate(line):
            if cell == "#":
                x, y = col * scale, row * scale
                d.rectangle((x, y, x + scale - 1, y + scale - 1),
                            fill=tokens.ACCENT + (255,))
    return img.resize((size, size), Image.NEAREST)


def logo(path, height):
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.split()[3].getbbox())
    width = max(1, round(im.width * height / im.height))
    return im.resize((width, height), Image.LANCZOS)


def _chamfer_mask(w, h, r):
    """Crisp stepped corner mask: a single-pixel staircase, never a smooth arc."""
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for k in range(max(0, r)):
        d.rectangle((k, r - k, w - 1 - k, h - 1 - (r - k)), fill=255)
    if not r:
        d.rectangle((0, 0, w - 1, h - 1), fill=255)
    return mask


def badge(w, h, radius, fill, stroke):
    """Pixel badge: stepped rectangular outline plus flat interior, no AA."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    im.paste(stroke + (255,), (0, 0, w, h), _chamfer_mask(w, h, radius))
    im.paste(fill + (255,), (1, 1, w - 1, h - 1),
             _chamfer_mask(w - 2, h - 2, max(0, radius - 1)))
    return im
