"""Deterministic project thumbnails, contribution levels and streaks."""
import hashlib
from datetime import date, timedelta

from PIL import Image, ImageDraw

# language -> (container colour, pattern colour); all sampled from dark tints
PALETTE = {
    "html": ((117, 35, 12), (214, 72, 30)),
    "css": ((30, 44, 72), (66, 116, 190)),
    "javascript": ((72, 60, 18), (222, 200, 66)),
    "typescript": ((26, 44, 74), (52, 110, 190)),
    "python": ((28, 52, 62), (58, 128, 148)),
    "php": ((46, 30, 62), (128, 90, 176)),
    "java": ((58, 34, 22), (168, 96, 46)),
    "go": ((18, 52, 58), (60, 160, 176)),
    "rust": ((60, 32, 22), (176, 90, 50)),
    "default": ((58, 38, 24), (168, 82, 40)),
}
LEVEL_STEPS = (0, 1, 3, 6, 10)


def palette(language):
    return PALETTE.get((language or "").strip().lower(), PALETTE["default"])


def thumb_badge(name, language, size, radius):
    """Rounded container plus mirrored 12x12 pixel art, keyed by repository name."""
    container, pattern = palette(language)
    cells = 12
    block = size // cells
    pad = (size - block * cells) // 2
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=container + (255,))

    digest = hashlib.sha256(name.lower().encode()).digest()
    bits = [(digest[i // 8] >> (i % 8)) & 1 for i in range(cells * cells)]
    for row in range(cells):
        left = bits[row * cells:row * cells + cells // 2]
        for col, on in enumerate(left):
            if not on:
                continue
            for target in (col + 1, cells - 2 - col):
                x = pad + target * block
                y = pad + row * block
                d.rectangle((x, y, x + block - 1, y + block - 1), fill=pattern + (255,))
    return img


def level(count):
    if not count:
        return 0
    for index, step in enumerate(LEVEL_STEPS):
        if count <= step:
            return index
    return 4


def parse(days):
    out = []
    for value, count in days:
        try:
            out.append((date.fromisoformat(value), int(count)))
        except (TypeError, ValueError):
            continue
    out.sort()
    return out


def calendar_weeks(days, cols=26):
    """Sunday-first columns of 7 levels ending on the newest week."""
    parsed = parse(days)
    if not parsed:
        return [[] for _ in range(cols)]
    counts = dict(parsed)
    latest = parsed[-1][0]
    end = latest - timedelta(days=(latest.weekday() + 1) % 7)   # latest Sunday
    start = end - timedelta(days=7 * (cols - 1))
    return [[level(counts.get(start + timedelta(days=col * 7 + row), 0))
             for row in range(7)] for col in range(cols)]


def streaks(days):
    """(current, best) streak in days, using only days present in the data."""
    parsed = parse(days)
    if not parsed:
        return 0, 0
    counts = dict(parsed)
    best = current = 0
    previous = None
    for day, count in parsed:
        if count <= 0:
            current, previous = 0, None
            continue
        current = current + 1 if previous and (day - previous).days == 1 else 1
        best = max(best, current)
        previous = day

    latest = parsed[-1][0]
    tail = 0
    while counts.get(latest - timedelta(days=tail), 0) > 0:
        tail += 1
    return tail, best
