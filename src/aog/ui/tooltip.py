"""
Classes or Structs:
    Tooltip: Framed box of coloured text lines near the mouse.

Purpose:
    This module shows details about whatever the player points at.
    Long lines are wrapped so the box never leaves the screen.
    Items, monsters, stats and buttons all use the same box.

Description:
    The size method measures the wrapped lines, and draw keeps the box inside the window.
    The draw_above method centres the box over a button instead of following the mouse.
    Each line is a pair of text and colour prepared by the caller.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import SCREEN_HEIGHT, SCREEN_WIDTH
from aog.ui.constants import LINE_HEIGHT
from aog.ui.theme import UiTheme

Line = tuple[str, Color]
MAX_TEXT_WIDTH = 380
PADDING = 14
SCREEN_GAP = 6


class Tooltip:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def _wrapped(self, lines: list[Line]) -> list[Line]:
        return [
            (part, color)
            for text, color in lines
            for part in self._theme.text.wrap(text, MAX_TEXT_WIDTH)
        ]

    def size(self, lines: list[Line]) -> tuple[int, int]:
        lines = self._wrapped(lines)
        width = max(self._theme.text.fonts.width(text, 22) for text, _ in lines) + PADDING * 2
        return (width + 1) // 2 * 2, len(lines) * LINE_HEIGHT + PADDING + 8

    def draw(self, screen: pygame.Surface, lines: list[Line], pos: tuple[int, int]) -> pygame.Rect:
        width, height = self.size(lines)
        box = pygame.Rect(
            max(SCREEN_GAP, min(pos[0], SCREEN_WIDTH - width - SCREEN_GAP)),
            max(SCREEN_GAP, min(pos[1], SCREEN_HEIGHT - height - SCREEN_GAP)),
            width,
            height,
        )
        self._theme.frames.window(screen, box)
        for i, (text, color) in enumerate(self._wrapped(lines)):
            self._theme.text.draw(
                screen, text, (box.x + PADDING, box.y + 12 + i * LINE_HEIGHT), color
            )
        return box

    def draw_above(
        self, screen: pygame.Surface, lines: list[Line], anchor: tuple[int, int]
    ) -> pygame.Rect:
        width, height = self.size(lines)
        return self.draw(screen, lines, (anchor[0] - width // 2, anchor[1] - height))
