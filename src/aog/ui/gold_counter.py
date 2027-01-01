"""
Classes or Structs:
    GoldCounter: Shows how much gold the hero has.

Purpose:
    This module keeps the purse in sight at all times.
    Knowing what you can spend is part of every decision about the next shop.
    It sits beside the buttons under the small map, where nothing covers it.

Description:
    GoldCounter draws a small plate with a coin and a number.
    It reads the amount from the world each frame, so rewinds are right at once.
    It runs on the main thread and never changes anything.
"""

from __future__ import annotations

import pygame

from aog.ui.constants import GOLD_PLATE
from aog.ui.hud_state import HudState
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, MUTED, SAND


class GoldCounter:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(self, screen: pygame.Surface, hud: HudState) -> None:
        plate, gold = GOLD_PLATE, hud.world.gold
        self._theme.frames.plate(screen, plate)
        self._theme.icons.draw(screen, "coin", SAND, (plate.x + 10, plate.y + 8))
        color = BODY if gold else MUTED
        place = (plate.right - 14, plate.y + 12)
        self._theme.text.draw(screen, str(gold), place, color, right=True)
