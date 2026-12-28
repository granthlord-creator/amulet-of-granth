"""
Classes or Structs:
    None

Purpose:
    This module holds the layout of the character and bag screen.
    The window has three columns for gear, numbers and the bag.
    Gesture timings for double-clicks and drags live here too.

Description:
    PANEL is the screen's rectangle and SLOT_POS gives the top left corner of each gear slot.
    The bag is a grid of BAG_COLS by BAG_ROWS cells starting at BAG_ORIGIN, above DROP_ZONE.
    DOUBLE_CLICK_MS and DRAG_THRESHOLD tune how mouse gestures are read.
"""

from __future__ import annotations

import pygame

PANEL = pygame.Rect(20, 16, 1240, 688)
SLOT = 56
CELL = 56
CELL_GAP = 4
BAG_COLS, BAG_ROWS = 6, 5
BAG_ORIGIN = (880, 84)
BAG_WIDTH = BAG_COLS * (CELL + CELL_GAP) - CELL_GAP
FIG_SIZE = 160
FIG_CENTER = (222, 232)
DIVIDERS_X = (410, 858)
SLOT_POS = {
    "helmet": (194, 84),
    "cape": (58, 116),
    "hand1": (58, 188),
    "gloves": (58, 260),
    "ring1": (58, 332),
    "amulet": (330, 116),
    "hand2": (330, 188),
    "belt": (330, 260),
    "ring2": (330, 332),
    "armor": (126, 332),
    "boots": (194, 332),
    "ammo": (262, 332),
}
# The Warrior's second weapon set waits on the back, on both sides of the helmet.
SPARE_POS = {"spare1": (126, 84), "spare2": (262, 84)}
SPARE_HANDS = {"spare1": "hand1", "spare2": "hand2"}
DOUBLE_CLICK_MS = 350
DRAG_THRESHOLD = 5
ICON_SIZE = 48
SORT_BUTTON = pygame.Rect(BAG_ORIGIN[0], 40, 72, 30)
DROP_ZONE = pygame.Rect(BAG_ORIGIN[0], 616, 174, 60)
DESTROY_ZONE = pygame.Rect(BAG_ORIGIN[0] + 182, 616, 174, 60)
HELP_LINES = (
    "Arrows and Enter: use an item, or sort.",
    "Its letter or a double-click works too.",
    "Shift-click: drop. Delete key: destroy.",
)
