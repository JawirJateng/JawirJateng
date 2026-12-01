"""Design tokens, all measured from the reference assets."""

BG = (11, 16, 21)             # page background   #0b1015
CARD = (21, 27, 35)           # card fill         #151b23
CARD_STROKE = (38, 44, 54)    # card border       #262c36
CARD_STROKE_W = 1.6

TEXT = (240, 246, 252)        # #f0f6fc
TEXT_SOFT = (210, 216, 222)   # #f0f6fc at 86% over the card fill (About tagline)
TEXT_MUTED = (145, 152, 161)  # #9198a1
ACCENT = (63, 185, 80)        # #3fb950
RULE = (48, 54, 61)           # #30363d

# About technology badges: fill sampled from the supplied badge crop, brand
# colour on the border, near-white pixel label.
BADGE_FILL = (13, 20, 29)     # #0d141d
BADGE_TEXT = (223, 229, 235)

# Monitor feed inside the derived header: the reference screen is #04142c.
MONITOR_BG = (4, 20, 44)
MONITOR_HEAD = (201, 209, 217)   # #c9d1d9, the shell prompt line
MONITOR_LINE = (126, 231, 135)   # #7ee787, the commit lines

# GitHub contribution palette, exactly as the reference calendar uses it
LEVELS = [
    (27, 34, 44),    # #1b222c
    (14, 68, 41),    # #0e4429
    (0, 109, 50),    # #006d32
    (38, 166, 65),   # #26a641
    (57, 211, 83),   # #39d353
]

# Fonts are bundled so rendering never depends on the host having them.
FONT_PIXEL_BOLD = "assets/fonts/PixelOperator-Bold.ttf"
FONT_SANS = "assets/fonts/Inter-Regular.otf"
FONT_XBOLD = "assets/fonts/Inter-ExtraBold.otf"
FONT_MONO = "assets/fonts/JetBrainsMono-Regular.ttf"

# Type sizes, fitted to the reference ink boxes at 880px.
TYPE = {
    "about_name": (FONT_XBOLD, 29.5),
    "about_tagline": (FONT_SANS, 17.5),
    "about_meta": (FONT_SANS, 12),
    "card_title": (FONT_PIXEL_BOLD, 19.5),
    "card_desc": (FONT_SANS, 12.5),
    "card_lang": (FONT_SANS, 10),
    "badge_label": (FONT_SANS, 10),
    "activity_label": (FONT_MONO, 11),
    "activity_value": (FONT_XBOLD, 22),
}
