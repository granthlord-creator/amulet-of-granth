"""
Classes or Structs:
    None

Purpose:
    This module draws the fronts of the themed walls in the Crypts.
    A sick house, an ossuary and a buried graveyard should be told apart at a glance.
    Deep red stays out of them, because it belongs to the Queen alone.

Description:
    Each pattern is a Strategy function with the same shape as those of the Dungeon.
    The CRYPT_WALL_PATTERNS table finds it by the wall style of a BiomeTemplate.
    Look one carries the accent of the theme, as everywhere else.
"""

from __future__ import annotations

import random

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.core.types import Color
from aog.rendering.constants import CANVAS
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.sprites.wall_patterns import ACCENT_LOOK, FOOT, TOP, WallPattern

BOARD: Color = (92, 82, 74)


def plaster(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Lime wash over old stone, boarded up and marked on every fourth."""
    wall, rng = biome.wall, random.Random(look + 60)
    s.fill(cool(wall, 0.88), (0, TOP, CANVAS, FOOT - TOP))
    for _ in range(2):
        x, y = rng.randrange(0, 11), rng.randrange(6, 12)
        s.fill(cool(wall, 0.6), (x, y, rng.randrange(3, 6), 2))
        s.fill(cool(wall, 0.48), (x + 1, y + 2, 2, 1))
    s.fill(cool(wall, 0.62), (0, 13, CANVAS, 2))
    if look == ACCENT_LOOK:
        s.fill(cool(BOARD, 0.4), (3, 5, 10, 10))
        for y in (5, 8, 11):
            s.fill(BOARD, (2, y, 12, 2))
            s.fill(shade(BOARD, 1.2), (2, y, 12, 1))
        pygame.draw.line(s, biome.accent, (5, 6), (10, 12))
        pygame.draw.line(s, biome.accent, (10, 6), (5, 12))


def ossuary(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Rows of long bones, and skulls on every second."""
    wall, bone = biome.wall, biome.accent
    s.fill(cool(wall, 0.36), (0, TOP, CANVAS, FOOT - TOP))
    for y in (4, 12):
        for x in range(0, CANVAS, 4):
            s.fill(cool(bone, 0.62), (x, y, 3, 2))
            s.set_at((x + 1, y), cool(bone, 0.8))
    if look % 2:
        for x in (1, 9):
            s.fill(cool(bone, 0.82), (x, 6, 6, 4))
            s.fill(cool(bone, 0.7), (x + 1, 10, 4, 1))
            s.fill(cool(wall, 0.24), (x + 1, 8, 1, 1))
            s.fill(cool(wall, 0.24), (x + 4, 8, 1, 1))
    else:
        for y in (7, 9):
            s.fill(cool(bone, 0.6), (0, y, CANVAS, 1))
            s.fill(cool(bone, 0.76), (2, y - 1, 2, 1))
            s.fill(cool(bone, 0.76), (11, y - 1, 2, 1))


def buried(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Packed earth with roots, and pale blue flowers on every fourth."""
    wall, rng = biome.wall, random.Random(look + 80)
    s.fill(cool(wall, 0.62), (0, TOP, CANVAS, FOOT - TOP))
    for _ in range(5):
        x, y = rng.randrange(0, 14), rng.randrange(5, 14)
        s.fill(cool(wall, rng.choice((0.5, 0.8))), (x, y, 2, 1))
    for x in (rng.randrange(1, 7), rng.randrange(8, 15)):
        for y in range(TOP, TOP + rng.randrange(5, 9)):
            s.set_at((x, y), cool(wall, 0.94))
            x = min(FOOT, max(0, x + rng.choice((-1, 0, 0, 1))))
    if look == ACCENT_LOOK:
        for x, y in ((4, 7), (9, 10), (12, 6)):
            s.fill((62, 82, 70), (x, y + 1, 1, 3))
            s.fill(biome.accent, (x - 1, y, 3, 1))
            s.set_at((x, y - 1), biome.accent)


CRYPT_WALL_PATTERNS: dict[str, WallPattern] = {
    "plaster": plaster,
    "ossuary": ossuary,
    "buried": buried,
}
