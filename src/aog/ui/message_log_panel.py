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
from aog.ui.constants import LOG_PLATE
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, FAINT, MUTED

PADDING = 14
INDENT = "  "


class MessageLogPanel:
    def __init__(self, theme: UiTheme) -> None:
        self._theme = theme

    def lines(self, world: World) -> list[tuple[str, Color]]:
        text, reading = self._theme.text, self._theme.reading
        room = (LOG_PLATE.h - 16) // reading.line_height
        width = LOG_PLATE.w - PADDING * 2 - text.fonts.width(INDENT, reading.size)
        lines: list[tuple[str, Color]] = []
        for age, message in enumerate(reversed(world.messages.recent(room))):
            color = BODY if age == 0 else MUTED if age < 3 else FAINT
            first, *rest = text.wrap(message, width, reading.size)
            lines = [(first, color), *((INDENT + line, color) for line in rest), *lines]
            if len(lines) >= room:
                break
        return lines[-room:]

    def draw(self, screen: pygame.Surface, world: World) -> None:
        self._theme.frames.plate(screen, LOG_PLATE)
        lines, reading = self.lines(world), self._theme.reading
        y = LOG_PLATE.bottom - 8 - len(lines) * reading.line_height
        for text, color in lines:
            place = (LOG_PLATE.x + PADDING, y)
            self._theme.text.draw(screen, text, place, color, reading.size)
            y += reading.line_height
