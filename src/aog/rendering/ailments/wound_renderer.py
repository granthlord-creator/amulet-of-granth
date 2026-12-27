"""
Classes or Structs:
    WoundRenderer: Draws open cuts, running blood and a small pool for a bleeding creature.

Purpose:
    This module shows at a glance that a creature is bleeding.
    A few drops alone are easy to miss in a busy fight.
    The wounds lie on top of any coat, so a burning enemy can visibly bleed too.

Description:
    The pool is drawn before the creature and the cuts after it.
    Cuts are painted onto a copy of the sprite's shape, so no blood hangs in the air.
    Blood runs down in steps with the clock, and nothing here changes the world.
"""

from __future__ import annotations

import pygame

from aog.core.types import Color
from aog.rendering.constants import TILE

BLOOD: Color = (206, 28, 42)
FRESH: Color = (255, 92, 92)
DARK: Color = (104, 10, 24)
POOL: Color = (156, 18, 32)
# Where each cut starts and ends, and how far its blood runs, as shares of the body.
CUTS = (
    ((0.38, 0.46), (0.24, 0.54), 0.24),
    ((0.76, 0.56), (0.62, 0.64), 0.28),
)
PIXEL = 2
RUN_SPEED = 0.7
POOL_WIDTH, POOL_HEIGHT = 20, 6


class WoundRenderer:
    @staticmethod
    def pool(screen: pygame.Surface, corner: tuple[float, float], size: tuple[int, int]) -> None:
        """Blood on the ground under the feet."""
        middle, floor = round(corner[0] + size[0] / 2), round(corner[1] + size[1])
        pool = pygame.Rect(0, 0, min(POOL_WIDTH, TILE), POOL_HEIGHT)
        pool.midbottom = (middle, floor + PIXEL)
        pygame.draw.ellipse(screen, DARK, pool.inflate(PIXEL * 2, PIXEL))
        pygame.draw.ellipse(screen, POOL, pool.inflate(-PIXEL * 2, -PIXEL))

    @classmethod
    def cuts(
        cls,
        screen: pygame.Surface,
        white: pygame.Surface,
        corner: tuple[float, float],
        clock: float,
    ) -> None:
        """Open cuts on the body with blood running out of them."""
        body = white.get_bounding_rect()
        blood = pygame.Surface(white.get_size(), pygame.SRCALPHA)
        for i, (start, end, length) in enumerate(CUTS):
            a, b = cls._place(body, start), cls._place(body, end)
            pygame.draw.line(blood, DARK, (a[0], a[1] + PIXEL), (b[0], b[1] + PIXEL), PIXEL)
            pygame.draw.line(blood, BLOOD, a, b, PIXEL)
            x, y = max(a, b, key=lambda point: point[1])
            run = round(body.height * length)
            pygame.draw.rect(blood, BLOOD, (x - PIXEL // 2, y, PIXEL, run))
            drop = round(run * ((clock * RUN_SPEED + i / len(CUTS)) % 1.0)) // PIXEL * PIXEL
            pygame.draw.rect(blood, FRESH, (x - PIXEL // 2, y + drop, PIXEL, PIXEL * 2))
        blood.blit(white, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        screen.blit(blood, corner)

    @staticmethod
    def _place(body: pygame.Rect, share: tuple[float, float]) -> tuple[int, int]:
        x = body.x + round(body.width * share[0]) // PIXEL * PIXEL
        return x, body.y + round(body.height * share[1]) // PIXEL * PIXEL
