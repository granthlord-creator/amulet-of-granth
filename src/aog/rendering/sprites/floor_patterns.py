"""
Classes or Structs:
    FloorSpot: Frozen place of one floor tile inside a repeating pattern.

Purpose:
    This module gives every area a ground of its own, from cobbles to trodden earth.
    Only the pattern and the material change, because floors must never compete with monsters.
    All of them keep the brightness of the plain flagstones.

Description:
    Each pattern is a Strategy function that draws on a small canvas already filled with the colour.
    The FLOOR_PATTERNS table finds it by the floor style of a BiomeTemplate.
    Patterns wider than one tile read the odd and even columns and rows of the FloorSpot.
"""

from __future__ import annotations

import random
from collections.abc import Callable
from dataclasses import dataclass

import pygame

from aog.core.types import Color
from aog.rendering.constants import CANVAS
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.pixel_canvas import shade

LAST = CANVAS - 1
SEAM, SOFT, LIT = 0.82, 0.9, 1.08


@dataclass(frozen=True, slots=True)
class FloorSpot:
    variant: int
    odd_column: bool
    odd_row: bool

    @property
    def rng(self) -> random.Random:
        return random.Random(self.variant * 7 + 3 + 50 * self.odd_column + 100 * self.odd_row)


FloorPattern = Callable[[pygame.Surface, Color, FloorSpot], None]


def cobbles(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Small round stones in shifted rows."""
    rng = spot.rng
    for row in range(4):
        y, shift = row * 4, 0 if row % 2 else -3
        for x in range(shift, CANVAS, 6):
            stone = cool(color, rng.choice((0.96, 0.98, 1.0)))
            s.fill(stone, (x, y, 6, 4))
            s.fill(cool(color, 0.86), (x + 1, y + 3, 4, 1))
            s.fill(cool(color, 0.86), (x + 5, y + 1, 1, 2))
            for corner in ((x + 5, y), (x + 5, y + 3), (x, y + 3)):
                if 0 <= corner[0] < CANVAS:
                    s.set_at(corner, cool(color, SEAM))


def slabs(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Wide slabs that cover two by two tiles."""
    if spot.odd_column:
        s.fill(cool(color, SEAM), (LAST, 0, 1, CANVAS))
    else:
        s.fill(shade(color, 1.05), (0, 0, 1, CANVAS))
    if spot.odd_row:
        s.fill(cool(color, SEAM), (0, LAST, CANVAS, 1))
    else:
        s.fill(shade(color, 1.05), (0, 0, CANVAS, 1))
    if spot.variant == 5:
        pygame.draw.lines(s, cool(color, 0.78), False, ((2, 3), (6, 6), (7, 11), (12, 13)))


def hewn(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Bare rock with a few chisel marks and no seams at all."""
    rng = spot.rng
    for _ in range(3):
        x, y, length = rng.randrange(1, 11), rng.randrange(1, 14), rng.randrange(2, 5)
        s.fill(cool(color, SOFT), (x, y, length, 1))
        s.fill(shade(color, 1.05), (x + 1, y + 1, length - 1, 1))


def diamonds(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Square tiles, every second one with a worn diamond cut into it."""
    s.fill(cool(color, 0.86), (LAST, 0, 1, CANVAS))
    s.fill(cool(color, 0.86), (0, LAST, CANVAS, 1))
    if spot.odd_column == spot.odd_row:
        points = ((7, 2), (12, 7), (7, 12), (2, 7))
        pygame.draw.polygon(s, cool(color, 0.95), points)
        pygame.draw.polygon(s, cool(color, 0.87), points, 1)


def earth(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Trodden soil with pebbles."""
    rng = spot.rng
    for _ in range(5):
        x, y = rng.randrange(0, 13), rng.randrange(0, 15)
        s.fill(cool(color, 0.93), (x, y, rng.randrange(2, 4), 1))
    for _ in range(2):
        x, y = rng.randrange(1, 14), rng.randrange(1, 14)
        s.set_at((x, y), shade(color, 1.12))
        s.set_at((x, y + 1), cool(color, SEAM))


def planks(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Boards laid side by side, with a joint here and there."""
    rng = spot.rng
    for row in range(4):
        y = row * 4
        s.fill(shade(color, rng.choice((0.97, 1.0, 1.03))), (0, y, CANVAS, 3))
        s.fill(cool(color, SEAM), (0, y + 3, CANVAS, 1))
    joint = rng.randrange(4)
    x = rng.randrange(3, 13)
    s.fill(cool(color, SEAM), (x, joint * 4, 1, 3))
    s.set_at((x - 2, joint * 4 + 1), cool(color, 0.76))


def wet(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Smooth stone with thin films of water."""
    if spot.odd_row:
        s.fill(cool(color, SOFT), (0, LAST, CANVAS, 1))
    rng = spot.rng
    if spot.variant in (0, 2, 4):
        x, y = rng.randrange(1, 6), rng.randrange(3, 9)
        pygame.draw.ellipse(s, cool(color, 0.92), (x, y, 9, 5))
        s.fill(shade(color, 1.12), (x + 2, y + 1, 3, 1))


def cave(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Uneven rock in soft steps."""
    rng = spot.rng
    y = rng.randrange(3, 12)
    for x in range(0, CANVAS, 2):
        y = min(14, max(1, y + rng.choice((-1, 0, 0, 1))))
        s.fill(cool(color, 0.91), (x, y, 2, 1))
        s.fill(shade(color, 1.04), (x, y + 1, 2, 1))
    s.set_at((rng.randrange(15), rng.randrange(15)), cool(color, SEAM))


def checker(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """The light and dark tiles of a chapel, close enough in tone to stay calm."""
    s.fill(shade(color, 1.03) if spot.odd_column == spot.odd_row else cool(color, 0.92))
    s.fill(cool(color, 0.85), (LAST, 0, 1, CANVAS))
    s.fill(cool(color, 0.85), (0, LAST, CANVAS, 1))


def herringbone(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Narrow bricks that lean against each other."""
    seam = cool(color, 0.87)
    for start in range(-CANVAS, CANVAS * 2, 8):
        pygame.draw.line(s, seam, (start, 0), (start + 7, 7))
        pygame.draw.line(s, seam, (start + 7, 8), (start, LAST))
    s.fill(seam, (0, 7 if spot.odd_row else LAST, CANVAS, 1))


def gravel(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Loose grit with a pale splinter now and then."""
    rng = spot.rng
    for _ in range(12):
        tone = rng.choice((0.88, 0.93, 1.06))
        s.set_at((rng.randrange(CANVAS), rng.randrange(CANVAS)), shade(color, tone))
    if spot.variant in (1, 5):
        x, y = rng.randrange(2, 11), rng.randrange(2, 13)
        s.fill(shade(color, 1.3), (x, y, 3, 1))


def soil(s: pygame.Surface, color: Color, spot: FloorSpot) -> None:
    """Dug earth with a few withered blades of grass."""
    earth(s, color, spot)
    if spot.variant in (1, 4):
        rng = spot.rng
        x, y = rng.randrange(3, 12), rng.randrange(5, 13)
        for dx, height in ((0, 3), (2, 2), (-2, 2)):
            s.fill((66, 78, 70), (x + dx, y - height, 1, height))


FLOOR_PATTERNS: dict[str, FloorPattern] = {
    "cobbles": cobbles,
    "slabs": slabs,
    "hewn": hewn,
    "diamonds": diamonds,
    "earth": earth,
    "planks": planks,
    "wet": wet,
    "cave": cave,
    "checker": checker,
    "herringbone": herringbone,
    "gravel": gravel,
    "soil": soil,
}
