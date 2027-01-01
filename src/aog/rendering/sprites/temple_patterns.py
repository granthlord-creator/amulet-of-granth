"""
Classes or Structs:
    None

Purpose:
    This module gives the temple its clean white stone.
    Every slab is polished, and thin lines of gold and silver keep the white from looking empty.
    No crack and no stain is allowed in here.

Description:
    Both functions have the same shape as the patterns of other biomes and join their tables.
    Gold dots mark the corners where four slabs meet, so the floor reads as one large pattern.
    Every fourth wall tile carries a golden sun between its silver lines.
"""

from __future__ import annotations

import pygame

from aog.content.biome_template import BiomeTemplate
from aog.core.types import Color
from aog.rendering.constants import CANVAS
from aog.rendering.sprites.pixel_canvas import shade
from aog.rendering.sprites.floor_patterns import FloorSpot

LAST = CANVAS - 1
WHITE = (255, 255, 255)
SEAM = (178, 185, 204)
SILVER = (196, 205, 222)
GOLD, GOLD_DARK = (234, 186, 88), (178, 128, 50)
SUN_LOOK = 1


def marble(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Polished slabs of two by two tiles with a golden stud where they meet."""
    checked = spot.odd_column == spot.odd_row
    s.fill(shade(color, 1.05 if checked else 0.99))
    for i in range(3):
        x = (spot.variant * 5 + i * 6) % CANVAS
        pygame.draw.line(s, shade(color, 1.1), (x, 0), (x - 7, LAST))
    edge = LAST if spot.odd_column else 0
    row = LAST if spot.odd_row else 0
    s.fill(SEAM if spot.odd_column else WHITE, (edge, 0, 1, CANVAS))
    s.fill(SEAM if spot.odd_row else WHITE, (0, row, CANVAS, 1))
    s.fill(GOLD, (edge - spot.odd_column, row - spot.odd_row, 2, 2))


def temple(s: pygame.Surface, biome: BiomeTemplate, look: int) -> None:
    """Tall white panels between a golden and a silver line."""
    wall = biome.wall
    s.fill(wall, (0, 4, CANVAS, 11))
    s.fill(WHITE, (0, 3, CANVAS, 1))
    s.fill(GOLD, (0, 4, CANVAS, 1))
    s.fill(GOLD_DARK, (0, 5, CANVAS, 1))
    s.fill(shade(wall, 1.12), (2, 7, 12, 5))
    s.fill(SEAM, (2, 11, 12, 1))
    s.fill(SEAM, (13, 7, 1, 5))
    s.fill(SEAM, (0, 6, 1, 7))
    s.fill(SILVER, (0, 13, CANVAS, 1))
    s.fill(shade(wall, 0.8), (0, 14, CANVAS, 1))
    if look == SUN_LOOK:
        s.fill(GOLD, (6, 8, 4, 2))
        s.fill(GOLD, (7, 7, 2, 4))
        s.fill(WHITE, (7, 8, 1, 1))
