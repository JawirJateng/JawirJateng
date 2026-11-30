"""Text helpers: ink-box placement, wrapping, clipping."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def font(key, size):
    return ImageFont.truetype(str(ROOT / key), size)


def ink(text, font_key, size, fill, tracking=0.0, stroke=0):
    """Render text and crop to its ink box; None when the text has no ink."""
    if not text:
        return None
    f = font(font_key, size)
    canvas = Image.new("RGBA", (2600, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    pen = 80.0
    for ch in text:
        d.text((pen, 60), ch, font=f, fill=fill + (255,), stroke_width=stroke,
               stroke_fill=fill + (255,))
        pen += f.getlength(ch) + tracking
    box = canvas.getbbox()
    return canvas.crop(box) if box else None


def wrap(value, font_key, size, max_width, max_lines):
    """Word wrap to `max_width`, appending an ellipsis when content is dropped."""
    f = font(font_key, size)
    words, lines, line = value.split(), [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if f.getlength(candidate) <= max_width or not line:
            line = candidate
            continue
        lines.append(line)
        line = word
        if len(lines) == max_lines:
            line = ""
            break
    if line and len(lines) < max_lines:
        lines.append(line)

    used = sum(len(part.split()) for part in lines)
    if used < len(words) and lines:
        while lines:
            candidate = lines[-1] + "\u2026"
            if f.getlength(candidate) <= max_width:
                lines[-1] = candidate
                break
            if " " in lines[-1]:
                lines[-1] = lines[-1].rsplit(" ", 1)[0]
            else:
                lines.pop()
    return lines


def clip(value, font_key, size, max_width):
    f = font(font_key, size)
    if f.getlength(value) <= max_width:
        return value
    while value and f.getlength(value + "\u2026") > max_width:
        value = value[:-1]
    return value + "\u2026"
