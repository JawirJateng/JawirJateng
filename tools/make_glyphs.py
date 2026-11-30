"""Build assets/glyphs.json: the exact 5x7 pixel face used by the references.

Glyphs present in the reference SVGs are lifted cell-for-cell (they draw their
labels as 2px/4px blocks, so the grid is recoverable exactly, including the
per-character horizontal offset). Missing characters come from Pixel Operator 8,
which is the same 5x7 design the references were drawn with.
"""
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PENDING = ROOT / "assets" / "ref_glyphs2.json"
PO8 = ROOT / "assets" / "fonts" / "PixelOperator8.ttf"
OUT = ROOT / "assets" / "glyphs.json"

LETRICS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
MARKS = "-.:+,/;"


def po8(ch):
    font = ImageFont.truetype(str(PO8), 8)
    im = Image.new("L", (60, 40), 0)
    ImageDraw.Draw(im).text((10, 8), ch, font=font, fill=255)
    im = im.point(lambda v: 255 if v >= 96 else 0)
    box = im.getbbox()
    if not box:
        return None
    rows = ["".join("#" if im.getpixel((x, y)) else "." for x in range(box[0], box[2]))
            for y in range(box[1], box[3])]
    return rows


def aligned(rows):
    """Place a rasterised glyph on the 7-row grid, preserving its vertical seat."""
    if len(rows) > 7:
        return None
    prefix = (7 - len(rows))
    return ["." * len(rows[0])] * prefix + rows


def main():
    ref = json.loads(PENDING.read_text(encoding="utf-8"))
    glyphs, marks = {}, {}

    for ch, g in ref.items():
        if ch in LETRICS:
            glyphs[ch] = {"cells": g["cells"], "x": g["x"]}
    glyphs["I"] = {"cells": ref["I"]["cells"], "x": 0}

    for ch in LETRICS:
        if ch in glyphs:
            continue
        rows = aligned(po8(ch) or [])
        if rows:
            glyphs[ch] = {"cells": rows, "x": 0}

    for ch in MARKS:
        rows = po8(ch)
        if rows:
            marks[ch] = {"cells": aligned(rows), "x": 0}

    OUT.write_text(json.dumps({"glyphs": glyphs, "marks": marks}, indent=0, sort_keys=True),
                   encoding="utf-8")
    print("glyph chars:", "".join(sorted(glyphs)))
    print("marks:", "".join(sorted(marks)))
    print("missing:", [c for c in LETRICS if c not in glyphs])


if __name__ == "__main__":
    main()
