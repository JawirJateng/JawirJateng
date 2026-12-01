"""Self-check for the generator: run `python tests/check.py`."""
import json
import sys
from pathlib import Path

from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import art
import build
import data
import layout
import pixelfont
import sections
import tokens

FIXTURE = ROOT / "tests" / "fixtures" / "snapshot.json"


def check_layout():
    assert layout.Y_ABOUT > layout.TOP_MARGIN + layout.HEADER_H
    assert layout.Y_STATS > layout.Y_ABOUT + layout.ABOUT_H
    assert layout.Y_ROW1 > layout.Y_STATS + layout.STATS_H
    assert layout.Y_ACTIVITY > layout.Y_ROW2 + layout.CARD_H
    assert layout.Y_ACTIVITY + layout.ACTIVITY_H <= layout.PAGE_H


def check_streaks():
    days = [("2026-01-01", 1), ("2026-01-02", 2), ("2026-01-03", 0), ("2026-01-04", 1)]
    assert art.streaks(days) == (1, 2), art.streaks(days)
    assert art.streaks([]) == (0, 0)
    assert art.streaks([("2026-01-01", 0)]) == (0, 0)


def check_levels():
    assert art.level(0) == 0
    assert art.level(1) == 1
    assert art.level(11) == 4


def check_calendar():
    weeks = art.calendar_weeks([("2026-03-01", 3)], 26)
    assert len(weeks) == 26
    assert all(len(column) == 7 for column in weeks)
    assert 1 <= weeks[25][0] <= 4


def check_glyphs():
    for ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789":
        assert pixelfont.width(ch, 2) > 0
    assert pixelfont.width("AB", 2) == 22
    assert pixelfont.height(4) == 28


def check_icons():
    for language, slug in (("Python", "python"), ("HTML", "html5"), ("C++", "cpp")):
        path = ROOT / "assets" / "icons" / f"{slug}.png"
        assert path.exists(), path
        assert build.sections.language_icon(language) == path
    assert build.sections.language_icon("COBOL") is None


def check_contribution_parse():
    assert data._count("No contributions on March 3rd.") == 0
    assert data._count("7 contributions on March 3rd.") == 7


def check_fixture_build():
    """The fixture snapshot renders and produces every committed image."""
    result = build.build(snapshot=FIXTURE)
    numbers = result["profile"]["stats"]
    assert all(value != "" for value in numbers)
    assert len(numbers) == 4
    for name in ("header", "about", "stats", "projects_heading", "activity"):
        assert (ROOT / "generated" / f"{name}.png").exists()
    for index in range(1, 5):
        assert (ROOT / "generated" / f"card_{index}.png").exists()

    from PIL import Image
    for path in (ROOT / "generated").glob("*.png"):
        with Image.open(path) as img:
            assert img.size[0] in (415, 422, 880), (path, img.size)

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "generated/header.png" in readme
    assert "generated/card_1.png?v=" in readme
    assert readme.index("header.png") < readme.index("about.png") < readme.index("stats.png")
    assert readme.index("stats.png") < readme.index("card_1.png")
    assert readme.index("card_4.png") < readme.index("activity.png")

    if any(project for project in result["profile"]["project_rows"][0]):
        assert "https://github.com/" in readme


def check_monitor():
    """The header feed only paints inside the measured screen rect."""
    lines = ["$ git log --oneline", "Wallpaper-Pixel: Update README.md"]
    blank = sections.header_image(None)
    fed = sections.header_image(lines)
    assert blank.size == fed.size
    m = sections.MONITOR
    inside = (m["x"], m["y"], m["x"] + m["w"], m["y"] + m["h"])
    outside = ImageChops.difference(blank, fed).convert("L")
    diff_box = outside.crop((0, 0, inside[0], 452)).getbbox()
    assert diff_box is None, diff_box
    assert outside.crop((inside[2], 0, 880, 452)).getbbox() is None
    assert outside.crop((0, 0, 880, inside[1])).getbbox() is None
    assert outside.crop((0, inside[3], 880, 452)).getbbox() is None
    assert sections.header_image([]).size == blank.size


def check_about_copy():
    """The About line is built from the real bio, never from invented copy."""
    cfg = build.load_config()
    user = {"bio": "NNN", "name": "Yudhistira."}
    repos = [{"name": "JawirJateng", "fork": False, "pushed_at": "2026-11-30T10:00:00Z"},
             {"name": "Wallpaper-Pixel", "fork": False, "pushed_at": "2026-11-29T10:00:00Z"},
             {"name": "Older", "fork": False, "pushed_at": "2026-01-01T10:00:00Z"}]
    assert build.latest_repo(repos, cfg["username"]) == "Wallpaper-Pixel"
    assert build.latest_repo([], cfg["username"]) is None
    lines = build.tagline_lines(cfg, user, repos)
    assert lines == ["NNN. Working on Wallpaper-Pixel right now."], lines
    assert build.tagline_lines({**cfg, "about": {"tagline": "", "line2": ""}},
                               {"bio": ""}, []) == []


def check_badges():
    """Badge row: config-driven, inside the About card, and icon-mapped."""
    cfg = build.load_config()
    techs = cfg["about"].get("techs")
    assert techs, techs
    b = layout.BADGES
    assert b["y"] + b["height"] <= layout.ABOUT_H, (b["y"], b["height"])
    for label in techs:
        key = sections.BADGE_ICONS.get(label.strip().lower())
        assert key, label
        assert (ROOT / "assets" / "icons" / f"{key}.png").exists(), key
    assert sections.BADGE_ICONS.get("cobol") is None  # unmapped -> text-only fallback
    assert sections.badge_icon("COBOL") is None
    assert sections.badge_icon("JavaScript").name == "javascript.png"

    # Every configured badge must be drawn and stay clear of the avatar frame.
    from PIL import Image
    page = Image.new("RGBA", (layout.PAGE_W, layout.ABOUT_H), (0, 0, 0, 0))
    sections.draw_badges(page, techs)
    box = page.getbbox()
    assert box is not None, "no badge was drawn"
    assert box[3] <= layout.ABOUT_H, box
    assert box[2] <= layout.ABOUT["avatar"]["x"], box

    # Badge labels use the same font family as the rest of the card text.
    assert tokens.TYPE["badge_label"][0] == tokens.FONT_SANS


CHECKS = [value for name, value in sorted(globals().items()) if name.startswith("check_")]


def main():
    for check in CHECKS:
        check()
        print(f"ok  {check.__name__}")
    print(f"{len(CHECKS)} checks passed")


if __name__ == "__main__":
    main()
