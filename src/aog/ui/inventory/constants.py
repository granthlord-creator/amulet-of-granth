"""
Classes or Structs:
    None

Purpose:
    This module holds the layout of the character and bag screen.
    Slot positions around the character figure and the bag grid are fixed here.
    Gesture timings for double-clicks and drags live here too.

Description:
    PANEL is the screen's rectangle and SLOT_POS gives the top left corner of every gear slot.
    The bag is a grid of BAG_COLS by BAG_ROWS cells starting at BAG_ORIGIN.
    DOUBLE_CLICK_MS and DRAG_THRESHOLD tune how mouse gestures are read.
"""

from __future__ import annotations

import pygame

PANEL = pygame.Rect(120, 40, 1040, 640)
SLOT = 56
CELL = 56
CELL_GAP = 4
BAG_COLS, BAG_ROWS = 6, 5
BAG_ORIGIN = (700, 130)
FIG_SIZE = 168
FIG_CENTER = (390, 232)
DIVIDER_X = 650
SLOT_POS = {
    "helmet": (362, 66),
    "cape": (226, 140),
    "hand1": (226, 204),
    "gloves": (226, 268),
    "ring1": (226, 332),
    "amulet": (498, 140),
    "hand2": (498, 204),
    "belt": (498, 268),
    "ring2": (498, 332),
    "armor": (326, 332),
    "boots": (398, 332),
    "ammo": (498, 76),
}
DOUBLE_CLICK_MS = 350
DRAG_THRESHOLD = 5
ICON_SIZE = 48
HELP_LINES = (
    "Drag items to equip, unequip or rearrange.",
    "Double-click (or right-click) to equip, take off or use.",
    "Drag an item off this window to drop it.",
    "Equipping takes a turn. Sorting your bag is free.",
    "Press I or Esc to close.",
)
