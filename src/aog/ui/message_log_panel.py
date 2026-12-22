"""
Classes or Structs:
    MessageLogPanel: Plate with the latest messages in the bottom right corner.

Purpose:
    This module tells the player what just happened.
    Long messages used to run underneath the hotbar, where they could not be read.
    Wrapped lines on a plate stay inside their own corner.

Description:
    The lines method wraps recent messages and keeps the newest ones that fit.
    The newest message is bright and older ones fade, so new text stands out.
    Messages come from the world's MessageLog and are never changed here.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.ecs.world import World
from aog.ui.constants import LINE_HEIGHT, LOG_LINES, LOG_PLATE
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, FAINT, MUTED

PADDING = 14
INDENT = "  "


class MessageLogPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def lines(self, world: World) -> list[tuple[str, Color]]:
        width = LOG_PLATE.w - PADDING * 2 - self._theme.text.fonts.width(INDENT, 22)
        lines: list[tuple[str, Color]] = []
        for age, message in enumerate(reversed(world.messages.recent(LOG_LINES))):
            color = BODY if age == 0 else MUTED if age < 3 else FAINT
            first, *rest = self._theme.text.wrap(message, width)
            lines = [(first, color), *((INDENT + line, color) for line in rest), *lines]
            if len(lines) >= LOG_LINES:
                break
        return lines[-LOG_LINES:]

    def draw(self, screen: pygame.Surface, world: World) -> None:
        self._theme.frames.plate(screen, LOG_PLATE)
        lines = self.lines(world)
        y = LOG_PLATE.bottom - 8 - len(lines) * LINE_HEIGHT
        for text, color in lines:
            self._theme.text.draw(screen, text, (LOG_PLATE.x + PADDING, y), color)
            y += LINE_HEIGHT
