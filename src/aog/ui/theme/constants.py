"""
Classes or Structs:
    None

Purpose:
    This module holds the colours of the hourglass theme.
    Brass, night glass, sand and time blue are used the same way on every screen.
    Changing a colour here changes the whole interface.

Description:
    NIGHT and GLASS shades fill screens and panels, and BRASS shades build frames.
    SOURCE_COLORS gives each origin of a stat its own colour, shared by the sheet and tooltips.
    UNIT is the size of one art pixel on screen and matches the sprites.
"""

from __future__ import annotations

UNIT = 2

NIGHT = (13, 12, 24)
NIGHT_LIFT = (20, 19, 38)
GLASS = (24, 25, 44)
GLASS_LIFT = (38, 40, 66)
GLASS_EDGE = (62, 66, 100)
OUTLINE = (6, 5, 12)
BRASS_DARK = (88, 54, 34)
BRASS = (170, 116, 54)
BRASS_LIGHT = (238, 198, 116)
SAND = (240, 200, 90)
SAND_DARK = (188, 134, 58)
SAND_DEEP = (84, 60, 38)
TIME = (120, 210, 255)
TIME_DARK = (44, 96, 140)
DREAM = (190, 164, 255)
PARCHMENT = (232, 216, 172)
PARCHMENT_DARK = (190, 166, 118)
INK = (44, 32, 36)
BODY = (240, 236, 228)
MUTED = (164, 160, 182)
FAINT = (104, 104, 136)
GAIN = (124, 222, 128)
LOSS = (240, 96, 84)
BLOOD = (206, 48, 52)
BLOOD_DARK = (66, 20, 34)
MANA = (84, 128, 236)
MANA_DARK = (22, 28, 74)
MANA_TEXT = (148, 184, 255)

SOURCE_COLORS: dict[str, tuple[int, int, int]] = {
    "base": MUTED,
    "race": (255, 156, 88),
    "class": SAND,
    "level": TIME,
    "perk": (255, 144, 196),
    "gear": GAIN,
    "magic": (208, 140, 255),
    "attribute": PARCHMENT,
}
