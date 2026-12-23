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
from aog.ui.theme import UiTheme

Line = tuple[str, Color]
MAX_TEXT_WIDTH = 380
PADDING = 14
SCREEN_GAP = 6
LARGE_WIDTH = 1.4
NORMAL = (22, 22)


class Tooltip:
    def __init__(self, theme: UiTheme, max_text_width: int = MAX_TEXT_WIDTH) -> None:
        self._theme = theme
        self._max_text_width = max_text_width

    def _layout(self, lines: list[Line]) -> tuple[list[Line], int, int, int]:
        """Wrapped lines, letter size, line height and box height; huge texts stay small."""
        reading = self._theme.reading
        styles = [(reading.size, reading.line_height, LARGE_WIDTH)] if reading.large else []
        for size, line, factor in (*styles, (*NORMAL, 1.0)):
            width = int(self._max_text_width * factor)
            wrapped = [
                (part, color)
                for text, color in lines
                for part in self._theme.text.wrap(text, width, size)
            ]
            height = len(wrapped) * line + PADDING + 8
            if height <= SCREEN_HEIGHT - SCREEN_GAP * 2:
                break
        return wrapped, size, line, height

    def size(self, lines: list[Line]) -> tuple[int, int]:
        wrapped, size, _, height = self._layout(lines)
        width = max(self._theme.text.fonts.width(text, size) for text, _ in wrapped)
        return (width + PADDING * 2 + 1) // 2 * 2, height

    def draw(self, screen: pygame.Surface, lines: list[Line], pos: tuple[int, int]) -> pygame.Rect:
        width, height = self.size(lines)
        box = pygame.Rect(
            max(SCREEN_GAP, min(pos[0], SCREEN_WIDTH - width - SCREEN_GAP)),
            max(SCREEN_GAP, min(pos[1], SCREEN_HEIGHT - height - SCREEN_GAP)),
            width,
            height,
        )
        self._theme.frames.window(screen, box)
        wrapped, size, line, _ = self._layout(lines)
        for i, (text, color) in enumerate(wrapped):
            place = (box.x + PADDING, box.y + 12 + i * line)
            self._theme.text.draw(screen, text, place, color, size)
        return box

    def draw_above(
        self, screen: pygame.Surface, lines: list[Line], anchor: tuple[int, int]
    ) -> pygame.Rect:
        width, height = self.size(lines)
        return self.draw(screen, lines, (anchor[0] - width // 2, anchor[1] - height))
