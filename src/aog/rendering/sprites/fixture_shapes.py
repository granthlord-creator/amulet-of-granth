"""
Classes or Structs:
    None

Purpose:
    This module draws what stands in the open where a theme has no pillars.
    A camp has posts, a nest has stalagmites and a graveyard has bare trees.
    They block the way and the view exactly like a pillar does.

Description:
    Each shape is a Strategy function that draws on the small transparent canvas.
    The FIXTURE_SHAPES table finds it by the obstacle name of a BiomeTemplate.
    FixturePainter adds the dark outline and enlarges the result.
"""

from __future__ import annotations

from collections.abc import Callable

import pygame

from aog.core.types import Color
from aog.rendering.sprites.color_mood import cool
from aog.rendering.sprites.pixel_canvas import shade

BARK: Color = (88, 78, 78)


def post(s: pygame.Surface, wall: Color) -> None:
    """A sharpened log bound with rope."""
    s.fill(cool(wall, 0.9), (5, 3, 6, 11))
    s.fill(shade(wall, 1.25), (5, 3, 2, 11))
    s.fill(cool(wall, 0.62), (9, 3, 2, 11))
    s.fill(shade(wall, 1.35), (7, 1, 2, 2))
    for y in (6, 11):
        s.fill(shade(wall, 1.45), (5, y, 6, 1))
        s.fill(cool(wall, 0.5), (5, y + 1, 6, 1))
    s.fill(cool(wall, 0.6), (4, 14, 8, 1))


def stalagmite(s: pygame.Surface, wall: Color) -> None:
    """A spire of rock with a smaller one beside it."""
    pygame.draw.polygon(s, cool(wall, 0.9), ((6, 1), (10, 14), (2, 14)))
    pygame.draw.polygon(s, cool(wall, 0.6), ((7, 3), (10, 14), (7, 14)))
    pygame.draw.line(s, shade(wall, 1.35), (6, 2), (4, 11))
    pygame.draw.polygon(s, cool(wall, 0.8), ((12, 7), (14, 14), (10, 14)))
    pygame.draw.line(s, shade(wall, 1.2), (12, 8), (11, 12))


def dead_tree(s: pygame.Surface, wall: Color) -> None:
    """A bare tree that has not seen the sky for ages."""
    light = shade(BARK, 1.35)
    s.fill(BARK, (7, 5, 2, 10))
    s.fill(light, (7, 6, 1, 8))
    s.fill(cool(BARK, 0.7), (5, 14, 6, 1))
    for start, end in (((7, 8), (3, 4)), ((8, 7), (12, 3)), ((8, 10), (13, 7)), ((7, 5), (6, 1))):
        pygame.draw.line(s, BARK, start, end)
    for point in ((2, 3), (4, 3), (13, 2), (11, 2), (14, 6), (7, 1)):
        s.set_at(point, light)


FIXTURE_SHAPES: dict[str, Callable[[pygame.Surface, Color], None]] = {
    "post": post,
    "stalagmite": stalagmite,
    "dead_tree": dead_tree,
}
