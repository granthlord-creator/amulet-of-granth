"""
Classes or Structs:
    CryptDecorPainter: Draws the small things that lie on the floors of the Crypts.

Purpose:
    This module litters the Crypts with what a long funeral leaves behind.
    Candles, dead roses and torn cloth dress the floor without blocking it.
    They never change the rules, so the eye can wander freely.

Description:
    CryptDecorPainter is a Strategy that picks a drawing by the kind of decor.
    Everything is drawn on the small pixel canvas and enlarged, with a seeded stream per variant.
    It works on the main thread, because it creates pygame surfaces.
"""

from __future__ import annotations

import random

import pygame

from aog.core.types import Color
from aog.rendering.constants import CANVAS, OUTLINE, TILE
from aog.world.decor_type import DecorType

WAX, WAX_DARK = (232, 222, 196), (176, 160, 140)
FLAME, FLAME_RIM = (255, 236, 160), (255, 170, 70)
ROSE, ROSE_DARK, STEM = (134, 34, 46), (84, 24, 40), (64, 66, 58)
CLOTH, CLOTH_LIGHT = (40, 34, 50), (62, 54, 76)


class CryptDecorPainter:
    @classmethod
    def paint(cls, kind: int, variant: int) -> pygame.Surface | None:
        drawings = {
            DecorType.CANDLES: cls._candles,
            DecorType.ROSES: cls._roses,
            DecorType.CLOTH: cls._cloth,
        }
        draw = drawings.get(DecorType(kind))
        if draw is None:
            return None
        s = pygame.Surface((CANVAS, CANVAS), pygame.SRCALPHA)
        draw(s, random.Random(kind * 10 + variant))
        return pygame.transform.scale(s, (TILE, TILE))

    @staticmethod
    def _candles(s: pygame.Surface, rng: random.Random) -> None:
        for x in rng.sample((2, 5, 8, 11), rng.choice((2, 3))):
            foot, tall = rng.randint(10, 13), rng.randint(3, 5)
            s.fill(OUTLINE, (x - 1, foot - tall, 4, tall + 1))
            s.fill(WAX_DARK, (x - 1, foot, 4, 1))
            s.fill(WAX, (x, foot - tall, 2, tall))
            s.fill(WAX_DARK, (x + 1, foot - tall + 1, 1, tall - 1))
            s.fill(FLAME_RIM, (x, foot - tall - 2, 2, 2))
            s.set_at((x, foot - tall - 1), FLAME)

    @staticmethod
    def _roses(s: pygame.Surface, rng: random.Random) -> None:
        for _ in range(2):
            x, y = rng.randint(2, 9), rng.randint(3, 11)
            for step in range(4):
                s.set_at((x + 2 + step, y + 1 + step // 2), STEM)
            s.fill(ROSE_DARK, (x, y, 3, 2))
            s.fill(ROSE, (x, y, 2, 1))
        for _ in range(3):
            s.set_at((rng.randint(1, 14), rng.randint(2, 14)), ROSE_DARK)

    @staticmethod
    def _cloth(s: pygame.Surface, rng: random.Random) -> None:
        x, y = rng.randint(1, 4), rng.randint(3, 7)
        for row, (left, width) in enumerate(((1, 6), (0, 9), (1, 9), (0, 8), (2, 7), (5, 3))):
            s.fill(CLOTH, (x + left, y + row, width, 1))
        folds: tuple[tuple[int, int, Color], ...] = ((2, 1, CLOTH_LIGHT), (5, 3, CLOTH_LIGHT))
        for left, row, color in folds:
            s.fill(color, (x + left, y + row, 3, 1))
