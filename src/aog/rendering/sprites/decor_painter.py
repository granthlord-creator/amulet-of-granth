"""
Classes or Structs:
    DecorPainter: Paints the translucent cosmetic overlays for floor decor.

Purpose:
    This module draws ash, bones, cracks, moss, blood and scorch marks on floor tiles.
    Decor gives every branch its own mood, such as mossy or burned.
    It has no effect on play.

Description:
    DecorPainter draws on a transparent tile-sized surface with alpha colours.
    Each overlay uses a private random stream seeded by decor kind and variant, so it is stable.
    Unknown decor values return None so the map builder can skip them.
"""

from __future__ import annotations

import random

import pygame

from aog.rendering.constants import TILE
from aog.rendering.sprites.crypt_decor_painter import CryptDecorPainter
from aog.rendering.sprites.household_painter import HouseholdPainter
from aog.world.decor_type import DecorType

HOUSEHOLD = (DecorType.BLOOD, DecorType.BEDROLL, DecorType.COBWEB, DecorType.SLIME)


class DecorPainter:
    def __init__(self) -> None:
        self._household = HouseholdPainter()

    def paint(self, kind: int, variant: int) -> pygame.Surface | None:
        if kind in HOUSEHOLD:
            return self._household.paint(DecorType(kind).name.lower())
        rng = random.Random(kind * 10 + variant)
        s = pygame.Surface((TILE, TILE), pygame.SRCALPHA)
        if kind == DecorType.ASH:
            for _ in range(6):
                x, y = rng.randrange(6, 24), rng.randrange(10, 26)
                pygame.draw.ellipse(s, (120, 115, 110, 150), (x, y, rng.randrange(4, 9), 3))
        elif kind == DecorType.BONES:
            bone = (215, 210, 190)
            x, y = rng.randrange(6, 18), rng.randrange(8, 20)
            pygame.draw.line(s, bone, (x, y), (x + 8, y + 4), 2)
            pygame.draw.circle(s, bone, (x, y), 2)
            pygame.draw.circle(s, bone, (x + 8, y + 4), 2)
            if variant % 2:
                pygame.draw.circle(s, bone, (x + 12, y - 2), 3)
                s.set_at((x + 11, y - 2), (40, 30, 30))
        elif kind == DecorType.CRACK:
            x, y = rng.randrange(4, 12), rng.randrange(4, 12)
            points = [(x, y)]
            for _ in range(4):
                x, y = x + rng.randrange(2, 6), y + rng.randrange(1, 6)
                points.append((min(x, 30), min(y, 30)))
            pygame.draw.lines(s, (25, 20, 22, 200), False, points, 1)
        elif kind == DecorType.SCORCH:
            pygame.draw.ellipse(s, (20, 15, 15, 90), (4, 6, 24, 18))
            pygame.draw.ellipse(s, (20, 15, 15, 80), (9, 10, 14, 10))
        elif kind == DecorType.MOSS:
            for _ in range(5):
                x, y = rng.randrange(3, 24), rng.randrange(4, 26)
                size = rng.randrange(4, 9)
                pygame.draw.ellipse(s, (66, 98, 52, 190), (x, y, size, size - 2))
                s.fill((104, 142, 74, 170), (x + 2, y + 1, 2, 2))
        else:
            return CryptDecorPainter.paint(kind, variant)
        return s
