"""Pixel text on the reference 5x7 glyph grid.

The references paint every pixel-style label as NxN square blocks on a 5x7
grid: 2px blocks for headings and stat labels, 4px blocks for stat numbers,
3px blocks for the PROJECTS header. Glyph bitmaps live in `assets/glyphs.json`
and were lifted from the reference SVGs cell for cell, including each
character's horizontal cell offset.

Advance is `5 * block + tracking` pixels, which reproduces the measured pitch:
12px for 2px labels, 24px for 4px numbers, 17px for the 3px PROJECTS header.
"""
import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GLYPH_FILE = ROOT / "assets" / "glyphs.json"

CAP_ROWS = 7
CAP_CELLS = 5


@lru_cache(maxsize=1)
def data():
    return json.loads(GLYPH_FILE.read_text(encoding="utf-8"))


def _lookup(ch):
    d = data()
    return d["glyphs"].get(ch.upper()) or d["marks"].get(ch)


def width(text, block, tracking=None):
    if not text:
        return 0
    tracking = block if tracking is None else tracking
    return len(text) * (CAP_CELLS * block + tracking) - tracking


def height(block):
    return CAP_ROWS * block


def draw(px, text, x, top, block, fill, tracking=None):
    """Paint `text` with the glyph-grid origin at (x, top).

    `px(x, y, w, h, fill)` must paint one solid block. Returns the painted width.
    """
    tracking = block if tracking is None else tracking
    advance = CAP_CELLS * block + tracking
    for index, ch in enumerate(text):
        glyph = _lookup(ch)
        if glyph is None:
            continue
        gx = x + index * advance + glyph["x"] * block
        for row_index, row in enumerate(glyph["cells"]):
            for cell_index, cell in enumerate(row):
                if cell == "#":
                    px(gx + cell_index * block, top + row_index * block,
                       block, block, fill)
    return width(text, block, tracking)
