"""Section renderers, placed on the measured 880px page grid."""
import json
from pathlib import Path

from PIL import Image, ImageDraw

import art
import draw
import layout
import pixelfont
import text
import tokens

ROOT = Path(__file__).resolve().parent.parent

# Technology label -> bundled icon file (assets/icons). Labels without an icon
# entry fall back to a text-only badge; nothing is invented.
BADGE_ICONS = {
    "html": "html5", "css": "css3", "javascript": "javascript", "js": "javascript",
    "typescript": "typescript", "ts": "typescript", "python": "python", "php": "php",
    "laravel": "laravel", "react": "react", "next.js": "nextjs", "nextjs": "nextjs",
    "node": "nodejs", "nodejs": "nodejs", "docker": "docker", "mysql": "mysql",
    "postgres": "postgresql", "postgresql": "postgresql", "sql": "mysql",
    "tailwind": "tailwindcss", "tailwindcss": "tailwindcss", "c": "c", "c++": "cpp",
    "cpp": "cpp", "c#": "csharp", "csharp": "csharp", "java": "java", "go": "go",
    "rust": "rust", "ruby": "ruby", "vue": "vuejs", "vuejs": "vuejs",
    "svelte": "svelte", "dart": "dart", "swift": "swift", "kotlin": "kotlin",
    "bash": "shell", "shell": "shell", "r": "r", "lua": "lua", "scala": "scala",
    "elixir": "elixir", "haskell": "haskell", "matlab": "matlab", "perl": "perl",
    "figma": "figma", "unity": "unity", "blender": "blender",
    "solidity": "solidity", "latex": "latex", "markdown": "markdown", "vim": "vim",
    "qgis": "qgis", "arcgis": "arcgis", "argis": "arcgis",
}

LANG_ICONS = {
    "html": "html5", "css": "css3", "javascript": "javascript", "typescript": "typescript",
    "python": "python", "java": "java", "c": "c", "c++": "cpp", "c#": "csharp",
    "go": "go", "rust": "rust", "php": "php", "ruby": "ruby", "swift": "swift",
    "kotlin": "kotlin", "dart": "dart", "shell": "shell", "bash": "shell",
    "batchfile": "powershell", "powershell": "powershell", "vue": "vuejs",
    "svelte": "svelte", "dockerfile": "docker", "r": "r", "jupyter notebook": "jupyter",
    "jupyter": "jupyter", "lua": "lua", "scala": "scala", "elixir": "elixir",
    "haskell": "haskell", "matlab": "matlab", "perl": "perl", "solidity": "solidity",
    "tex": "latex", "markdown": "markdown", "vim script": "vim", "blade": "laravel",
    "plpgsql": "postgresql", "sql": "mysql", "scss": "sass", "sass": "sass",
    "glsl": "c", "hlsl": "c", "assembly": "c",
}


def language_icon(language):
    """Deterministic primary-language to bundled Devicon mapping."""
    key = (language or "").strip().lower()
    slug = LANG_ICONS.get(key) or LANG_ICONS.get(key.replace(" ", ""))
    if not slug:
        return None
    path = ROOT / "assets" / "icons" / f"{slug}.png"
    return path if path.exists() else None


# ------------------------------------------------------------------------- header
MONITOR = {"x": 338, "y": 126, "w": 216, "h": 123, "pad": 6, "size": 11, "line": 17}


def header_image(monitor_lines=None):
    """Header Polosan.png at 880 wide, optionally with a commit feed on screen.

    The source PNG is never modified; the feed is painted onto the derived
    image only, inside the measured screen rect. Text is clipped to the screen
    and the base stays blank whenever there is nothing to show.
    """
    src = Image.open(ROOT / "references" / "Header Polosan.png").convert("RGB")
    h = round(src.height * layout.PAGE_W / src.width)
    img = src.resize((layout.PAGE_W, h), Image.LANCZOS).convert("RGBA")
    if not monitor_lines:
        return img

    m = MONITOR
    screen = (m["x"], m["y"], m["x"] + m["w"] - 1, m["y"] + m["h"] - 1)
    ImageDraw.Draw(img).rectangle(screen, fill=tokens.MONITOR_BG + (255,))

    width = m["w"] - 2 * m["pad"]
    top = m["y"] + m["pad"]
    for index, line in enumerate(monitor_lines[:m["h"] // m["line"]]):
        colour = tokens.MONITOR_HEAD if index == 0 else tokens.MONITOR_LINE
        clipped = text.clip(line, tokens.FONT_MONO, m["size"], width)
        draw.put_text(img, clipped, m["x"] + m["pad"], top,
                      tokens.FONT_MONO, m["size"], colour)
        top += m["line"]
    return img


# -------------------------------------------------------------------------- about
def avatar_art():
    """The reference avatar pixel art, lifted from About.svg cell for cell."""
    cells = json.loads((ROOT / "assets" / "avatar.json").read_text(encoding="utf-8"))
    w = max(c[0] + c[2] for c in cells)
    h = max(c[1] + c[3] for c in cells)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for x, y, cw, ch, colour in cells:
        d.rectangle((x, y, x + cw - 1, y + ch - 1), fill=tuple(colour) + (255,))
    return img


def badge_icon(label):
    """Bundled icon path for a technology label, None when unmapped."""
    key = BADGE_ICONS.get((label or "").strip().lower())
    return ROOT / "assets" / "icons" / f"{key}.png" if key else None


def badge_border(icon_path):
    """Border = the icon's dominant brand colour; light when the logo is dark."""
    if not icon_path or not icon_path.exists():
        return tokens.CARD_STROKE
    im = Image.open(icon_path).convert("RGBA")
    pixels = [p[:3] for p in im.getdata() if p[3] > 140]
    if not pixels:
        return tokens.CARD_STROKE
    brand = [p for p in pixels if max(p) - min(p) > 40]
    if not brand:
        return tokens.CARD_STROKE
    # Most frequent hue bucket, not the mean: Python is blue+yellow, and a
    # average of the two turns grey.
    buckets = {}
    for p in brand:
        key = tuple(c // 32 for c in p)
        buckets.setdefault(key, []).append(p)
    picked = max(buckets.values(), key=len)
    n = len(picked)
    colour = tuple(int(round(sum(p[i] for p in picked) / n)) for i in range(3))
    if max(colour) < 120:      # a near-black logo (Next.js) needs a visible edge
        return tokens.BADGE_TEXT
    return colour


def draw_badges(page, techs, base=0):
    """Technology badges in rows, wrapping when the next badge would overflow."""
    b = layout.BADGES
    limit = b["limit_x"]
    top = base + b["y"]
    x = b["x"]
    for label in techs:
        cap = label.strip().upper()
        if not cap:
            continue
        font_key, size = tokens.TYPE["badge_label"]
        piece = text.ink(cap, font_key, size, tokens.BADGE_TEXT, tracking=size * 0.06)
        label_w = piece.width if piece else 0
        icon_path = badge_icon(label)
        icon_h = min(b["icon"], b["height"] - 2 * b["pad"])
        icon = None
        icon_w = 0
        if icon_path and icon_path.exists():
            icon = Image.open(icon_path).convert("RGBA")
            icon = icon.crop(icon.split()[3].getbbox())
            icon_w = max(1, round(icon.width * icon_h / icon.height))
        lead = icon_w + b["gap"] if icon_w else 0
        width = b["pad"] + lead + label_w + b["tail"]
        if x + width > limit:            # wrap to the next badge row
            x = b["x"]
            top += b["height"] + b["row_gap"]
        page.alpha_composite(
            draw.badge(width, b["height"], b["radius"], tokens.BADGE_FILL,
                       badge_border(icon_path)), (x, top))
        if icon:
            page.alpha_composite(icon.resize((icon_w, icon_h), Image.LANCZOS),
                                 (x + b["pad"], top + (b["height"] - icon_h) // 2))
        if piece:
            page.alpha_composite(piece, (x + b["pad"] + lead,
                                         top + (b["height"] - piece.height) // 2))
        x += width + b["spacing"]


def draw_about(page, about, counts):
    a = layout.ABOUT
    av = a["avatar"]
    base = layout.Y_ABOUT
    draw.card(page, 0, base, layout.PAGE_W, layout.ABOUT_H, a["radius"])

    draw.pixel_text(page, "> ABOUT", a["text_x"], base + a["heading_top"],
                    a["heading_block"], tokens.ACCENT, tracking=2)

    font_key, size = tokens.TYPE["about_name"]
    draw.put_text(page, about["name"], a["text_x"], base + 81, font_key, size,
                  tokens.TEXT, tracking=-0.59)

    font_key, size = tokens.TYPE["about_tagline"]
    for index, line in enumerate(about["tagline_lines"][:a["tagline_lines"]]):
        draw.put_text(page, line, a["text_x"],
                       base + 128 + index * a["tagline_line_gap"],
                       font_key, size, tokens.TEXT_SOFT)

    font_key, size = tokens.TYPE["about_meta"]
    meta = (f"{counts['followers']} followers  \u00b7  {counts['repos']} repositories  "
            f"\u00b7  \u2605 {counts['stars']} stars")
    draw.put_text(page, meta, a["text_x"], base + 210, font_key, size, tokens.TEXT_MUTED)

    draw_badges(page, about.get("techs") or [], base)

    d = ImageDraw.Draw(page)
    d.rectangle((av["x"], base + av["y"], av["x"] + av["frame"] - 1,
                 base + av["y"] + av["frame"] - 1), outline=tokens.TEXT + (255,), width=3)
    page.alpha_composite(avatar_art(), (av["art_x"], base + av["art_y"]))


# -------------------------------------------------------------------------- stats
def draw_stats(page, values):
    s = layout.STATS
    base = layout.Y_STATS
    draw.card(page, 0, base, layout.PAGE_W, layout.STATS_H, s["radius"])
    for x, label, value in zip(s["columns"], s["labels"], values):
        draw.pixel_text(page, value, x, base + s["number_top"], s["number_block"], tokens.TEXT)
        draw.pixel_text(page, label, x, base + s["label_top"], s["label_block"],
                        tokens.TEXT_MUTED, tracking=2)


# ----------------------------------------------------------------------- projects
def draw_projects_heading(page):
    p = layout.PROJECTS_HEAD
    draw.pixel_text(page, "> PROJECTS", p["x"], layout.Y_PROJECTS_HEAD, p["block"],
                    tokens.ACCENT, tracking=2)
    draw.dashed(page, p["rule_y"], p["rule_from"], p["rule_to"], p["dash"], p["gap"])


def draw_card(page, x, y, w, project):
    c = layout.CARD
    draw.card(page, x, y, w, layout.CARD_H, c["radius"])

    thumb = c["thumb"]
    page.alpha_composite(
        art.thumb_badge(project["name"], project.get("language"), thumb["size"], thumb["radius"]),
        (x + thumb["x"], y + thumb["y"]))

    font_key, size = tokens.TYPE["card_title"]
    title = text.clip(project["name"], font_key, size,
                      w - c["title"]["x"] - c["lang"]["right"] - 60)
    draw.put_text(page, title, x + c["title"]["x"], y + c["title"]["ink_top"],
                  font_key, size, tokens.TEXT, tracking=c["title"]["tracking"])

    font_key, size = tokens.TYPE["card_desc"]
    lines = text.wrap(project.get("description") or "\u2014", font_key, size,
                      c["desc"]["width"], c["desc"]["max_lines"])
    for index, line in enumerate(lines):
        draw.put_text(page, line, x + c["desc"]["x"],
                      y + c["desc"]["ink_top"] + index * c["desc"]["line_gap"],
                      font_key, size, tokens.TEXT_MUTED)

    star = c["star"]
    page.alpha_composite(draw.star(star["icon"]), (x + star["x"], y + star["top"]))
    draw.pixel_text(page, str(project["stars"]), x + star["count_x"], y + star["top"],
                    star["count_block"], tokens.ACCENT)

    lang = c["lang"]
    label = (project.get("language") or "").strip() or "\u2014"
    font_key, size = tokens.TYPE["card_lang"]
    right = x + w - lang["right"]
    piece = text.ink(label, font_key, size, tokens.TEXT_MUTED)
    width = piece.width if piece else 0
    if piece:
        page.alpha_composite(piece, (right - width, y + lang["label_ink_top"]))
    icon_path = language_icon(project.get("language"))
    if icon_path:
        logo = draw.logo(icon_path, lang["icon"])
        page.alpha_composite(logo, (right - width - lang["label_gap"] - logo.width,
                                   y + lang["icon_top"]))


def draw_projects(page, rows):
    for index, pair in enumerate(rows):
        y = layout.Y_ROW1 if index == 0 else layout.Y_ROW2
        for column, project in zip(layout.CARDS, pair):
            if project is not None:
                draw_card(page, column["x"], y, column["w"], project)


# ----------------------------------------------------------------------- activity
def draw_activity(page, activity):
    a = layout.ACTIVITY
    base = layout.Y_ACTIVITY
    draw.card(page, 0, base, layout.PAGE_W, layout.ACTIVITY_H, a["radius"])
    draw.pixel_text(page, "> ACTIVITY", 36, base + a["heading_top"], a["heading_block"],
                    tokens.ACCENT, tracking=2)

    grid = a["grid"]
    d = ImageDraw.Draw(page)
    weeks = activity["weeks"]
    for col in range(grid["cols"]):
        for row in range(grid["rows"]):
            level = weeks[col][row] if col < len(weeks) and row < len(weeks[col]) else 0
            x = grid["x"] + col * (grid["cell"] + grid["gap"])
            y = base + grid["y"] + row * (grid["cell"] + grid["gap"])
            d.rectangle((x, y, x + grid["cell"] - 1, y + grid["cell"] - 1),
                        fill=tokens.LEVELS[level] + (255,))

    label_key, label_size = tokens.TYPE["activity_label"]
    value_key, value_size = tokens.TYPE["activity_value"]
    for label, label_top, value, value_top in zip(
            a["labels"], (84, 140, 196), activity["values"], (100, 156, 212)):
        draw.put_text(page, label, a["labels_x"], base + label_top, label_key, label_size,
                      tokens.TEXT_MUTED, tracking=label_size * 0.1)
        draw.put_text(page, value, a["labels_x"], base + value_top, value_key, value_size,
                      tokens.TEXT)


# ------------------------------------------------------------------------ compose
def compose(profile):
    page = draw.page(layout.PAGE_W, layout.PAGE_H)
    page.alpha_composite(header_image(profile.get("monitor_lines")), (0, layout.TOP_MARGIN))
    draw_about(page, profile["about"], profile["counts"])
    draw_stats(page, profile["stats"])
    draw_projects_heading(page)
    draw_projects(page, profile["project_rows"])
    draw_activity(page, profile["activity"])
    return page


def section_crops(page):
    return {
        "header": (0, layout.TOP_MARGIN, layout.PAGE_W, layout.TOP_MARGIN + layout.HEADER_H),
        "about": (0, layout.Y_ABOUT, layout.PAGE_W, layout.Y_ABOUT + layout.ABOUT_H),
        "stats": (0, layout.Y_STATS, layout.PAGE_W, layout.Y_STATS + layout.STATS_H),
        "projects_heading": (0, 848, layout.PAGE_W, 900),
        "activity": (0, layout.Y_ACTIVITY, layout.PAGE_W, layout.Y_ACTIVITY + layout.ACTIVITY_H),
    }


def card_crops(page):
    out = []
    for slot in range(4):
        column = layout.CARDS[slot % 2]
        y = layout.Y_ROW1 if slot < 2 else layout.Y_ROW2
        out.append(page.crop((column["x"], y, column["x"] + column["w"], y + layout.CARD_H)))
    return out


def save(img, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(path, optimize=True)
