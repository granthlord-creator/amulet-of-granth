"""
Classes or Structs:
    MessageLogPanel: Shows the latest game messages in the bottom right corner.

Purpose:
    This module tells the player what just happened in words.
    The newest message is bright and older ones are grey.
    Only the last few lines are shown so the map stays visible.

Description:
    MessageLogPanel reads the world's MessageLog and right aligns each line.
    The newest line sits at the bottom and older lines stack upwards.
    It runs on the main thread like every widget.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import GREY, SCREEN_HEIGHT, SCREEN_WIDTH, WHITE
from aog.rendering.text_renderer import TextRenderer
from aog.ui.constants import LINE_HEIGHT, LOG_LINES


class MessageLogPanel:
    def __init__(self, text: TextRenderer) -> None:
        self._text = text

    def draw(self, screen: pygame.Surface, world: World) -> None:
        messages = world.messages.recent(LOG_LINES)
        for i, message in enumerate(messages):
            age = len(messages) - i
            width = self._text.fonts.width(message, 22)
            position = (SCREEN_WIDTH - 16 - width, SCREEN_HEIGHT - 30 - (age - 1) * LINE_HEIGHT)
            self._text.draw(screen, message, position, WHITE if age == 1 else GREY, 22)
