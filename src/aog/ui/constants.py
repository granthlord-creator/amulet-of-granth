"""
Classes or Structs:
    None

Purpose:
    This module holds the layout and labels of the panels on the playing screen.
    Every panel has a fixed place here, so none of them can overlap another.
    The hotbar order, its keys and its explanations are defined once too.

Description:
    TIME_TOOLS, BOOK_TOOLS and TOOL_LOOKS describe the buttons every hero has.
    The rectangles are screen positions of the plates around the edge of the map.
    HUD_PLATES is also used to stop clicks on a panel from moving the character.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.systems.constants import REGEN_LIMIT_PCT
from aog.ui.theme.constants import DREAM, SAND, SOURCE_COLORS, TIME

TIME_TOOLS: tuple[tuple[str, str], ...] = (
    ("rewind", "rewind"),
    ("peek", "peek"),
    ("rest", "rest"),
)
BOOK_TOOLS: tuple[tuple[str, str], ...] = (
    ("bag", "bag"),
    ("spells", "spellbook"),
    ("travel", "travel"),
)
TOOL_LOOKS: dict[str, tuple[str, tuple[int, int, int]]] = {
    "rewind": ("rewind", TIME),
    "peek": ("eye", TIME),
    "rest": ("moon", DREAM),
    "bag": ("bag", SAND),
    "spells": ("book", SOURCE_COLORS["magic"]),
    "travel": ("boot", SAND),
}
# Name, what it does and what it costs.
HOTBAR_HINTS: dict[str, tuple[str, str, str]] = {
    "rewind": ("Rewind", "Takes back up to 3 turns, one per press.", "1 Time Sand"),
    "peek": ("Foresee", "Shows the next turns if you wait. Free.", ""),
    "rest": (
        "Rest",
        f"Restores all health and mana. Without it you only heal to {REGEN_LIMIT_PCT}%.",
        "1 Dream Sand",
    ),
    "bag": ("Character and bag", "Your gear and stats.", ""),
    "spells": ("Spellbook", "Choose the spells on this bar.", ""),
    "travel": ("Travel", "Go to any floor you know, if the way is safe.", ""),
}
HOTBAR_SIZE = 56
HOTBAR_GAP = 8
HOTBAR_MARGIN = 14
HOTBAR_ROW_STEP = HOTBAR_SIZE + 14
TOOL_SIZE = 44
TOOL_GAP = 12
TOOL_DROP = 16
PROMPT_RISE = 46

EDGE = 10
CLOCK_PLATE = pygame.Rect(EDGE, EDGE, 330, 66)
SUMMARY_PLATE = pygame.Rect(SCREEN_WIDTH - EDGE - 304, EDGE, 304, 112)
MINIMAP_PLATE = pygame.Rect(SCREEN_WIDTH - EDGE - 304, EDGE + 112 + 8, 304, 200)
VITALS_PLATE = pygame.Rect(EDGE, SCREEN_HEIGHT - EDGE - 110, 340, 110)
LOG_PLATE = pygame.Rect(SCREEN_WIDTH - EDGE - 396, SCREEN_HEIGHT - EDGE - 132, 396, 132)
GOLD_PLATE = pygame.Rect(MINIMAP_PLATE.right - 120, MINIMAP_PLATE.bottom + TOOL_DROP, 120, 40)
HUD_PLATES = (
    CLOCK_PLATE,
    SUMMARY_PLATE,
    MINIMAP_PLATE,
    GOLD_PLATE,
    VITALS_PLATE,
    LOG_PLATE,
)
HOTBAR_CENTER = (VITALS_PLATE.right + LOG_PLATE.left) // 2
LARGE_MAP_PLATE = pygame.Rect(60, 66, SCREEN_WIDTH - 120, SCREEN_HEIGHT - 124)

NOTICE_TOP = 14
