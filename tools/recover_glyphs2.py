"""Recover glyph bitmap + exact cell offset + width from the reference SVGs."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECT = re.compile(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*?fill="(#[0-9a-fA-F]{6})"')


def rects(name):
    t = (ROOT / "references" / name).read_text(encoding="utf-8")
    return [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in RECT.findall(t)]


def cells(rs, block, fill, x0, y0, ymax=None, xmax=None):
    out = set()
    for x, y, w, h, f in rs:
        if fill and f != fill:
            continue
        if x < x0 - .01 or y < y0 - .01:
            continue
        if ymax is not None and y >= ymax:
            continue
        if xmax is not None and x >= xmax:
            continue
        for r in range(int(round(h / block))):
            for c in range(int(round(w / block))):
                out.add((int(round((x - x0) / block)) + c, int(round((y - y0) / block)) + r))
    return out


def runs_of(cs):
    occ = sorted({c for c, _ in cs})
    out, cur = [], [occ[0]]
    for c in occ[1:]:
        if c - cur[-1] <= 1:
            cur.append(c)
        else:
            out.append((cur[0], cur[-1]))
            cur = [c]
    out.append((cur[0], cur[-1]))
    return out


def bitmap(cs, c0, c1, rows=7):
    return ["".join("#" if (c, r) in cs else "." for c in range(c0, c1 + 1)) for r in range(rows)]


glyphs = {}

# --- About heading: "> ABOUT", block 2, pitch 6 cells, origin x=36,y=40
cs = cells(rects("About.svg"), 2, "#3fb950", 36, 40, ymax=56)
runs = runs_of(cs)
index = 0
for ch in "> ABOUT":
    if ch == " ":
        index += 1
        continue
    run = next(r for r in runs if index * 6 <= r[0] < index * 6 + 6)
    glyphs.setdefault(ch, {
        "cells": bitmap(cs, run[0], run[1]),
        "x": run[0] - index * 6,
        "w": run[1] - run[0] + 1,
    })
    index += 1

# --- Stats numbers: block 4, top 18; groups at columns with own origins
rs = rects("Stats.svg")
# number groups each start at their own column x, which is not always on a
# shared 4px grid, so recover them group-locally.
NUMBERS = [(28, 190, "38"), (242, 430, "0"), (456, 560, "3"), (670, 800, "3D")]
for x0, xmax, text in NUMBERS:
    nb = cells(rs, 4, "#f0f6fc", x0, 18, ymax=46, xmax=xmax)
    nruns = runs_of(nb)
    assert len(nruns) == len(text), (x0, text, nruns)
    for index, (ch, run) in enumerate(zip(text, nruns)):
        glyphs.setdefault(ch, {"cells": bitmap(nb, run[0], run[1]),
                               "x": run[0] - index * 6, "w": run[1] - run[0] + 1})

# --- Stats labels: block 2, top 56; pitch 6 cells inside each label
lab = cells(rs, 2, "#9198a1", 0, 56, ymax=72)
lruns = runs_of(lab)
print("label runs (cells from x=0):", lruns)
labels = [(28, "COMMITS"), (242, "PULL REQS"), (456, "STARS"), (670, "BEST STREAK")]
for x0, word in labels:
    base = x0 // 2
    index = 0
    for ch in word:
        if ch == " ":
            index += 1
            continue
        want = base + index * 6
        run = next(r for r in lruns if want <= r[0] < want + 6)
        glyphs.setdefault(ch, {
            "cells": bitmap(lab, run[0], run[1]),
            "x": run[0] - want,
            "w": run[1] - run[0] + 1,
        })
        index += 1

for ch in sorted(glyphs):
    g = glyphs[ch]
    print(repr(ch), "off", g["x"], "w", g["w"], g["cells"])

Path(ROOT / "assets").mkdir(exist_ok=True)
(ROOT / "assets" / "ref_glyphs2.json").write_text(json.dumps(glyphs, indent=1), encoding="utf-8")
print("total", len(glyphs))
