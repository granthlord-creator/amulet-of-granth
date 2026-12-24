"""
Classes or Structs:
    LurkHintRenderer: Draws the trace a hidden monster leaves on its tile.

Purpose:
    This module keeps ambushes fair, because every hidden monster can be spotted.
    A twitching tail tip sticks out of some rubble where a snake is waiting.
    Players who watch the floor can walk around it or strike first.

Description:
    LurkHintRenderer is a stateless helper that EntityRenderer calls instead of drawing a sprite.
    The tail uses the blood colour of the monster's template, so no sprite is needed.
    It twitches only now and then, which draws the eye without shouting.
"""

from __future__ import annotations

import math

import pygame

from aog.core.types import Color
from aog.rendering.constants import TILE

STONES = ((5, 23, 11, 7), (14, 20, 12, 10), (22, 24, 8, 6))
STONE, STONE_LIGHT, OUTLINE = (92, 86, 90), (134, 126, 128), (20, 16, 22)


class LurkHintRenderer:
    @staticmethod
    def draw(screen: pygame.Surface, x: float, y: float, color: Color, clock: float) -> None:
        """Paint the hint with its tile's top left corner at x, y."""
        scale = TILE / 32
        twitch = math.sin(clock * 11) * 2 if clock % 2.4 < 0.7 else 0.0
        tail = [(14, 22), (11, 17), (13 + twitch / 2, 12), (18 + twitch, 9)]
        points = [(round(x + a * scale), round(y + b * scale)) for a, b in tail]
        pygame.draw.lines(screen, OUTLINE, False, points, max(3, round(6 * scale)))
        pygame.draw.lines(screen, color, False, points, max(2, round(3 * scale)))
        for left, top, width, height in STONES:
            stone = pygame.Rect(
                round(x + left * scale),
                round(y + top * scale),
                round(width * scale),
                round(height * scale),
            )
            pygame.draw.ellipse(screen, OUTLINE, stone.inflate(2, 2))
            pygame.draw.ellipse(screen, STONE, stone)
            shine = pygame.Rect(
                stone.x + 2, stone.y + 1, max(2, stone.w // 2), max(2, stone.h // 3)
            )
            pygame.draw.ellipse(screen, STONE_LIGHT, shine)
