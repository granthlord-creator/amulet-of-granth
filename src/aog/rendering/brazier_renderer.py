"""
Classes or Structs:
    BrazierRenderer: Draws lit, spilled and smashed braziers.

Purpose:
    This module shows which braziers of a boss hall can still be used.
    A burning bowl stands upright, and a used one lies on its side.
    The difference must be clear at a glance in the middle of a fight.

Description:
    BrazierRenderer reads the brazier tiles of the map and the lit ones of the world.
    Flames sway with the clock unless flickering is switched off.
    It draws before the light is applied, and the LightCollector adds the glow.
"""

from __future__ import annotations

import math

import numpy as np
import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE

IRON, IRON_LIGHT, IRON_DARK = (72, 70, 78), (118, 114, 122), (40, 38, 44)
FLAMES = (((206, 74, 22), 16, 16), ((250, 150, 42), 10, 12), ((255, 232, 150), 4, 7))
SWAY = 7.0


class BrazierRenderer:
    @classmethod
    def draw(
        cls,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        offset: tuple[int, int],
        clock: float,
        moving: bool,
    ) -> None:
        for x, y in world.game_map.braziers:
            if explored[x, y]:
                left, top = x * TILE + offset[0], y * TILE + offset[1]
                if (x, y) in world.braziers:
                    cls._lit(screen, left, top, clock + x + y * 2 if moving else 0.0)
                else:
                    cls._spent(screen, left, top)

    @staticmethod
    def _lit(screen: pygame.Surface, x: int, y: int, clock: float) -> None:
        for foot in (8, 22):
            pygame.draw.line(screen, IRON_DARK, (x + 15, y + 20), (x + foot, y + 30), 2)
        pygame.draw.rect(screen, IRON, (x + 6, y + 14, 20, 8))
        pygame.draw.rect(screen, IRON_LIGHT, (x + 4, y + 12, 24, 4))
        lean = math.sin(clock * SWAY) * 2
        for color, width, height in FLAMES:
            foot = y + 13
            tip = (x + 16 + lean, foot - height)
            left, right = (x + 16 - width // 2, foot), (x + 16 + width // 2, foot)
            pygame.draw.polygon(screen, color, [left, tip, right])

    @staticmethod
    def _spent(screen: pygame.Surface, x: int, y: int) -> None:
        pygame.draw.ellipse(screen, IRON_DARK, (x + 4, y + 20, 24, 9))
        pygame.draw.rect(screen, IRON, (x + 12, y + 14, 8, 14))
        pygame.draw.rect(screen, IRON_LIGHT, (x + 19, y + 11, 4, 18))
        pygame.draw.line(screen, IRON_DARK, (x + 12, y + 20), (x + 4, y + 16), 2)
