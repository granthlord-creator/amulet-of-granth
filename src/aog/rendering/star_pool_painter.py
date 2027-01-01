"""
Classes or Structs:
    StarPoolPainter: Paints the pool of starlight in the middle of the temple.

Purpose:
    This module fills the heart of the temple with a piece of the night sky.
    The dark water makes all the white around it shine even more.
    Its slow stars also show that time never stands still in here.

Description:
    The rim and the water are painted once, and only the stars are drawn every frame.
    Every star circles the middle and twinkles by the clock alone, so no state is kept.
    The stars come from a fixed seed, because this sky is always the same one.
"""

from __future__ import annotations

import math
import random

import pygame

from aog.core.types import Color
from aog.rendering.constants import TILE

SCALE = 2
WATER = (58, 40)
RIM = 5
STARS = 120
SEED = 100
GOLD: tuple[Color, ...] = ((124, 84, 36), (255, 224, 138), (234, 183, 80))
MARBLE: tuple[Color, ...] = ((255, 255, 255), (221, 225, 236))
NIGHT: tuple[Color, ...] = ((22, 26, 62), (28, 36, 84), (40, 54, 116), (62, 84, 156))
STAR_COLORS: tuple[Color, ...] = ((255, 255, 255), (214, 226, 255), (255, 232, 160))
TURN_SPEED = 0.05
BRIGHT, SHOWN = 0.75, 0.15


class StarPoolPainter:
    def __init__(self) -> None:
        self._basin = self._paint_basin()
        rng = random.Random(SEED)
        self._stars = [
            (
                math.sqrt(rng.random()) * 0.94,
                rng.random() * math.tau,
                rng.choice(STAR_COLORS),
                rng.uniform(0.8, 2.4),
            )
            for _ in range(STARS)
        ]

    def draw(
        self, screen: pygame.Surface, middle: tuple[int, int], offset: tuple[int, int], clock: float
    ) -> None:
        art = self._basin.copy()
        width, height = art.get_size()
        for reach, start, color, pace in self._stars:
            # Stars near the middle circle faster, like in a whirlpool.
            turn = start + clock * TURN_SPEED * (2 - reach)
            x = round(width / 2 + math.cos(turn) * reach * WATER[0])
            y = round(height / 2 + math.sin(turn) * reach * WATER[1])
            light = math.sin(clock * pace + start * 7)
            if light < -SHOWN:
                continue
            art.set_at((x, y), color)
            if light > BRIGHT:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    art.set_at((x + dx, y + dy), NIGHT[-1])
        big = pygame.transform.scale_by(art, SCALE)
        center = (
            middle[0] * TILE + TILE // 2 + offset[0],
            middle[1] * TILE + TILE // 2 + offset[1],
        )
        screen.blit(big, big.get_rect(center=center))

    @staticmethod
    def _paint_basin() -> pygame.Surface:
        size = ((WATER[0] + RIM) * 2 + 2, (WATER[1] + RIM) * 2 + 2)
        art = pygame.Surface(size, pygame.SRCALPHA)
        rings = [(RIM, GOLD[0]), (RIM - 1, GOLD[1]), (RIM - 2, MARBLE[0]), (1, MARBLE[1])]
        rings.append((0, GOLD[2]))
        rings += [(-1, NIGHT[0]), (-9, NIGHT[1]), (-22, NIGHT[2]), (-34, NIGHT[3])]
        for grow, color in rings:
            box = pygame.Rect(0, 0, (WATER[0] + grow) * 2, max(2, (WATER[1] + grow) * 2))
            box.center = (size[0] // 2, size[1] // 2)
            pygame.draw.ellipse(art, color, box)
        return art
