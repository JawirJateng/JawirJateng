"""Lift the About avatar pixel art out of the reference SVG into JSON cells."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECT = re.compile(r'<rect x="([\d.]+)" y="([\d.]+)" width="([\d.]+)" height="([\d.]+)"[^>]*?fill="(#[0-9a-fA-F]{6})"')


def main():
    svg = (ROOT / "references" / "About.svg").read_text(encoding="utf-8")
    cells = []
    for a, b, c, d, f in RECT.findall(svg):
        x, y, w, h = float(a), float(b), float(c), float(d)
        if x < 726:
            continue
        cells.append([round(x - 732), round(y - 65), round(w), round(h),
                      [int(f[i:i + 2], 16) for i in (1, 3, 5)]])
    (ROOT / "assets" / "avatar.json").write_text(json.dumps(cells), encoding="utf-8")
    print("avatar cells", len(cells),
          "extent", max(c[0] + c[2] for c in cells), max(c[1] + c[3] for c in cells))


if __name__ == "__main__":
    main()
