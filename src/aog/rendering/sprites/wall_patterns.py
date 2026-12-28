"""
Classes or Structs:
    None

Purpose:
    This module draws the fronts of the themed walls in the Dungeon.
    Walls carry most of an area's identity, so each one uses another material.
    A single accent colour per theme shows up on every fourth wall and nowhere else.

Description:
    Each pattern is a Strategy function that fills the part of a wall below its lit rim.
    The WALL_PATTERNS table finds it by the wall style of a BiomeTemplate.
    The look runs from zero to three along a wall, and look one carries the accent.
"""

from __future__ import annotations

import random
from collections.abc import Callable

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.rendering.constants import CANVAS, OUTLINE
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.pixel_canvas import shade

TOP, FOOT = 4, CANVAS - 1
ACCENT_LOOK = 1
WallPattern = Callable[[pygame.Surface, BiomeTemplate, int], None]


def fieldstone(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Rough stones of every size, set without much care."""
    wall, rng = biome.wall, random.Random(look + 21)
    for y, height in ((4, 4), (8, 3), (11, 4)):
        x = -rng.randrange(4)
        while x < CANVAS:
            width, tone = rng.randrange(4, 8), rng.choice((0.68, 0.76, 0.84))
            s.fill(cool(wall, tone), (x, y, width - 1, height - 1))
            s.fill(cool(wall, tone + 0.14), (x + 1, y, width - 3, 1))
            x += width


def ashlar(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Large dressed blocks, two courses high."""
    wall = biome.wall
    for row, y in enumerate((4, 10)):
        height = 5
        s.fill(cool(wall, 0.8), (0, y, CANVAS, height))
        s.fill(cool(wall, 0.96), (0, y, CANVAS, 1))
        if (look + row) % 2:
            s.fill(cool(wall, 0.42), (CANVAS - 1, y, 1, height))
        else:
            s.fill(cool(wall, 0.9), (0, y, 1, height))


def rock(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Living rock in slanting layers."""
    wall = biome.wall
    s.fill(cool(wall, 0.66), (0, TOP, CANVAS, FOOT - TOP))
    rng = random.Random(look + 40)
    for y in (5, 8, 12):
        x = 0
        while x < CANVAS:
            width = rng.randrange(3, 7)
            dy = rng.randrange(2)
            s.fill(cool(wall, 0.86), (x, y + dy, width, 1))
            s.fill(cool(wall, 0.5), (x, y + dy + 1, width, 1))
            x += width


def frieze(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Smooth panels under a carved band, with a bronze disc on every fourth."""
    wall = biome.wall
    s.fill(cool(wall, 0.78), (0, TOP, CANVAS, FOOT - TOP))
    for x in range(0, CANVAS, 4):
        s.fill(cool(wall, 0.5), (x, 5, 2, 1))
        s.fill(cool(wall, 0.5), (x + 2, 6, 2, 1))
    s.fill(cool(wall, 0.96), (0, 7, CANVAS, 1))
    s.fill(cool(wall, 0.5), (0, 8, CANVAS, 1))
    s.fill(cool(wall, 0.5), (0, 8, 1, 7))
    s.fill(cool(wall, 0.92), (1, 9, 1, 6))
    if look == ACCENT_LOOK:
        pygame.draw.circle(s, cool(biome.accent, 0.7), (8, 11), 3)
        pygame.draw.circle(s, biome.accent, (8, 11), 2)
        s.set_at((8, 11), cool(biome.accent, 0.5))


def palisade(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Sharpened logs tied together, with a war banner on every fourth."""
    wall = biome.wall
    s.fill(cool(wall, 0.3), (0, 0, CANVAS, FOOT))
    for i, x in enumerate(range(0, CANVAS, 4)):
        top = (i + look) % 2
        s.fill(cool(wall, 0.8), (x, top + 2, 3, FOOT - top - 2))
        s.fill(shade(wall, 1.1), (x, top + 2, 1, FOOT - top - 2))
        s.fill(shade(wall, 1.25), (x + 1, top, 1, 2))
    for y in (6, 12):
        s.fill(shade(wall, 1.28), (0, y, CANVAS, 1))
        s.fill(cool(wall, 0.45), (0, y + 1, CANVAS, 1))
    if look == ACCENT_LOOK:
        s.fill(cool(biome.accent, 0.75), (4, 5, 7, 7))
        s.fill(biome.accent, (5, 5, 5, 7))
        s.fill(cool(biome.accent, 0.75), (6, 12, 3, 1))
        s.fill((206, 200, 180), (6, 7, 1, 2))
        s.fill((206, 200, 180), (8, 7, 1, 2))


def wattle(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Woven sticks and patched cloth, with a dyed awning on every fourth."""
    wall = biome.wall
    for y in range(TOP, FOOT, 2):
        for x in range(0, CANVAS, 4):
            over = (x // 4 + y // 2) % 2
            s.fill(cool(wall, 0.9 if over else 0.66), (x, y, 4, 1))
            s.fill(cool(wall, 0.48), (x, y + 1, 4, 1))
    for x in (0, 8):
        s.fill(cool(wall, 0.98), (x, TOP, 1, FOOT - TOP))
    if look == ACCENT_LOOK:
        for x in range(0, CANVAS, 4):
            stripe = biome.accent if x % 8 else (176, 168, 146)
            s.fill(cool(stripe, 0.88), (x, 4, 4, 5))
            s.fill(cool(stripe, 0.7), (x + 1, 9, 2, 1))
        s.fill(shade(biome.accent, 1.15), (0, 4, CANVAS, 1))


def slimy(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Smooth old brickwork with slime running down every fourth."""
    wall = biome.wall
    for row, y in enumerate((4, 9)):
        s.fill(cool(wall, 0.74), (0, y, CANVAS, 5))
        s.fill(cool(wall, 0.88), (0, y, CANVAS, 1))
        s.fill(cool(wall, 0.52), (5 if row else 12, y, 1, 5))
    s.fill(cool(wall, 0.5), (0, 14, CANVAS, 1))
    if look == ACCENT_LOOK:
        for x, length in ((3, 5), (4, 8), (5, 6), (10, 3), (11, 6), (12, 4)):
            s.fill(biome.accent, (x, TOP, 1, length))
        for x, y in ((4, 11), (11, 9)):
            s.set_at((x, y), shade(biome.accent, 1.35))


def silken(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Cave rock behind old silk, thickest on every fourth."""
    rock(s, biome, look)
    silk = biome.accent
    if look == ACCENT_LOOK:
        for x in (2, 8, 13):
            pygame.draw.line(s, cool(silk, 0.8), (8, TOP), (x, FOOT - 1))
        for y, left, width in ((7, 6, 5), (10, 5, 7), (13, 3, 10)):
            s.fill(cool(silk, 0.66), (left, y, width, 1))
    elif look == 3:
        pygame.draw.line(s, cool(silk, 0.6), (0, TOP), (6, 9))
        pygame.draw.line(s, cool(silk, 0.6), (0, 8), (4, TOP))


def frame(biome: BiomeTemplate) -> pygame.Surface:
    """The lit rim and the dark joints that every wall front shares."""
    s, wall = pygame.Surface((CANVAS, CANVAS)), biome.wall
    s.fill(cool(wall, 0.42))
    s.fill(shade(wall, 1.18), (0, 0, CANVAS, 3))
    s.fill(shade(wall, 1.42), (0, 0, CANVAS, 1))
    s.fill(OUTLINE, (0, 3, CANVAS, 1))
    return s


WALL_PATTERNS: dict[str, WallPattern] = {
    "fieldstone": fieldstone,
    "ashlar": ashlar,
    "rock": rock,
    "frieze": frieze,
    "palisade": palisade,
    "wattle": wattle,
    "slimy": slimy,
    "silken": silken,
}
