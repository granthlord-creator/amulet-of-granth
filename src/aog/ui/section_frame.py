"""
Classes or Structs:
    SectionFrame: Marks the part of a screen that the keyboard is working on.

Purpose:
    This module answers which list the arrow keys are changing right now.
    A tinted title alone was too easy to miss when every list has a chosen row.
    The filled title plate and the frame stand out even without seeing the colour.

Description:
    SectionFrame draws a tinted frame behind a section and its title on top of the edge.
    An inactive section only gets its quiet title, so exactly one of them is ever lit.
    It runs on the main thread and keeps nothing between two frames.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import INK, MUTED

TINT = 38
EDGE = 2
PLATE_H = 28
PAD = 14


class SectionFrame:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def draw(
        self,
        screen: pygame.Surface,
        area: pygame.Rect,
        title: str,
        color: Color,
        active: bool,
    ) -> None:
        """Draw this before the rows, because the tint lies behind them."""
        text, size = self._theme.text, 26
        plate = pygame.Rect(0, 0, text.fonts.width(title, size) + PAD * 2, PLATE_H)
        plate.center = (area.centerx, area.y)
        if active:
            tint = pygame.Surface(area.size, pygame.SRCALPHA)
            tint.fill((*color, TINT))
            screen.blit(tint, area)
            pygame.draw.rect(screen, color, area, EDGE)
            screen.fill(color, plate)
        place = (plate.centerx, plate.y + 6)
        text.draw(
            screen, title, place, INK if active else MUTED, size, center=True,
            shadow=not active,
        )
