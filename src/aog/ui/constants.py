"""
Classes or Structs:
    None

Purpose:
    This module holds the layout and labels of the panels on the playing screen.
    Every panel has a fixed place here, so none of them can overlap another.
    The hotbar order, its keys and its explanations are defined once too.

Description:
    HOTBAR lists the slot id, key label and icon of each button from left to right.
    The rectangles are screen positions of the plates around the edge of the map.
    HUD_PLATES is also used to stop clicks on a panel from moving the character.
"""

from __future__ import annotations

import pygame

from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.theme.constants import BODY, LOSS, SAND, TIME

HOTBAR: tuple[tuple[str, str, str], ...] = (
    ("cleave", "1", "sword"),
    ("second_wind", "2", "heart"),
    ("rewind", "R", "rewind"),
    ("peek", "Tab", "eye"),
    ("bag", "I", "bag"),
)
HOTBAR_COLORS = {
    "cleave": BODY,
    "second_wind": LOSS,
    "rewind": TIME,
    "peek": TIME,
    "bag": SAND,
}
HOTBAR_HINTS: dict[str, tuple[str, str]] = {
    "cleave": ("Cleave", "Hits every enemy next to you."),
    "second_wind": ("Second Wind", "Heals 35% of your health."),
    "rewind": ("Rewind", "Takes back one turn for 1 Sand. Hold R to keep going."),
    "peek": ("Peek", "Shows one turn ahead for each Sand you hold. Free."),
    "bag": ("Character and bag", "Your gear, items and where your stats come from."),
}
HOTBAR_SIZE = 60
HOTBAR_GAP = 8
HOTBAR_MARGIN = 14
HOTBAR_WIDTH = len(HOTBAR) * (HOTBAR_SIZE + HOTBAR_GAP) - HOTBAR_GAP

EDGE = 10
CLOCK_PLATE = pygame.Rect(EDGE, EDGE, 330, 66)
SUMMARY_PLATE = pygame.Rect(SCREEN_WIDTH - EDGE - 304, EDGE, 304, 112)
VITALS_PLATE = pygame.Rect(EDGE, SCREEN_HEIGHT - EDGE - 84, 340, 84)
LOG_PLATE = pygame.Rect(SCREEN_WIDTH - EDGE - 432, SCREEN_HEIGHT - EDGE - 132, 432, 132)
HUD_PLATES = (CLOCK_PLATE, SUMMARY_PLATE, VITALS_PLATE, LOG_PLATE)

PROMPT_Y = SCREEN_HEIGHT - HOTBAR_MARGIN - HOTBAR_SIZE - 42
NOTICE_TOP = 14
LOG_LINES = 5
LINE_HEIGHT = 22
