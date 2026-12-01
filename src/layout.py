"""Reference-derived layout for the 880px page grid.

Every number is measured from `references/*.svg` and from
`references/github_profile_readme_combined_reference.png` (880x1564).
Section-relative values apply both to the composed page and to the
individually committed section images.
"""

PAGE_W = 880
PAGE_H = 1564

# ---- vertical page grid ----------------------------------------------------
TOP_MARGIN = 20
HEADER_H = 452                 # Header Polosan.png at 880 wide (1750x899)
Y_ABOUT = 490
Y_STATS = 738
Y_PROJECTS_HEAD = 856          # glyph top of "> PROJECTS"
Y_ROW1 = 911
Y_ROW2 = 1077
Y_ACTIVITY = 1280

# ---- About (card-relative) -------------------------------------------------
ABOUT_H = 230
ABOUT = {
    "radius": 14,
    "text_x": 36,
    "heading_top": 40,
    "heading_block": 2,
    "name_baseline": 104,
    "tagline_baseline": 140,
    "tagline_lines": 2,
    "tagline_line_gap": 22,
    "meta_baseline": 190,
    "avatar": {"x": 726, "y": 59, "frame": 124, "art_x": 732, "art_y": 65, "art": 120},
}

# ---- About technology badges -----------------------------------------------
# Measured off the supplied badge crop (badges 6, 32px tall in the reference):
# 4px stepped corner, ~1.2px brand border, 7px pixel cap label, icon then label.
# The row lives in the free strip under the meta line, so the 230px About card
# geometry from references/About.svg is untouched.
BADGES = {
    "x": 36,
    "y": 146,          # double badge row, between the tagline and the meta line
    "height": 22,
    "row_gap": 4,
    "radius": 3,
    "pad": 4,
    "tail": 9,
    "icon": 18,
    "gap": 6,
    "spacing": 6,
    "block": 1,
    "limit_x": 700,    # stay clear of the avatar frame at x=726
}

# ---- Stats (card-relative) -------------------------------------------------
STATS_H = 84
STATS = {
    "radius": 12,
    "columns": [28, 242, 456, 670],
    "number_top": 18,
    "number_block": 4,
    "label_top": 56,
    "label_block": 2,
    "labels": ["COMMITS", "PULL REQS", "STARS", "BEST STREAK"],
}

# ---- Projects --------------------------------------------------------------
PROJECTS_HEAD = {
    "block": 3,
    "x": 16,
    "rule_y": 865,          # page-absolute
    "rule_from": 202,
    "rule_to": 860,
    "dash": 6,
    "gap": 5,
}
CARD_H = 153
CARDS = [
    {"x": 16, "w": 415},
    {"x": 442, "w": 422},
]
CARD = {
    "radius": 10,
    "thumb": {"x": 14, "y": 32, "size": 94, "radius": 12},
    "title": {"x": 127, "ink_top": 29, "size": 21, "tracking": -1.1},
    "desc": {"x": 127, "ink_top": 55, "line_gap": 18, "width": 213, "max_lines": 3},
    "star": {"x": 127, "top": 124, "icon": 12, "count_x": 152, "count_block": 2},
    "lang": {"right": 19, "icon": 17, "icon_top": 122, "label_ink_top": 126,
             "label_gap": 11},
}

# ---- Activity (card-relative) ---------------------------------------------
ACTIVITY_H = 264
ACTIVITY = {
    "radius": 14,
    "heading_top": 40,
    "heading_block": 2,
    "grid": {"x": 36, "y": 86, "cell": 13, "gap": 3, "cols": 26, "rows": 7},
    "labels_x": 520,
    "labels": ["CURRENT STREAK", "BEST STREAK", "THIS YEAR"],
    "label_baselines": [92, 148, 204],
    "value_baselines": [118, 174, 230],
}
ACTIVITY_WEEKS = 26
