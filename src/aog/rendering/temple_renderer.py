"""
Classes or Structs:
    TempleRenderer: Draws the furniture of the temple, and the portals on any floor.

Purpose:
    This module turns the bare hall of the gods into a temple.
    Every god has a statue, two belongings and an altar on an inlay of gold and silver.
    It also draws the portal, which looks the same from both sides.

Description:
    TempleRenderer reads the positions from the TemplePlan, so pictures and blocked tiles always
    agree.
    Things are drawn from the back to the front, and the hero comes after all of them.
    The signs of the gods come from an injected painter, as they do for other altars.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.temple_painter import TemplePainter
from aog.rendering.star_pool_painter import StarPoolPainter
from aog.world.generators.temple_plan import CENTER, TemplePlan

SignPainter = Callable[[str], pygame.Surface]
SIGN_PREFIX = "altar_"
SIGN_DROP = 6


class TempleRenderer:
    def __init__(self, sign: SignPainter | None = None) -> None:
        self._sign = sign
        self._painter = TemplePainter()
        self._pool = StarPoolPainter()

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        offset: tuple[int, int],
        clock: float,
    ) -> None:
        if world.in_temple:
            self._furnish(screen, world, offset, clock)
        for spot in world.portals:
            if explored[spot]:
                self._stand(screen, self._painter.portal(clock), spot, offset)

    def _furnish(
        self, screen: pygame.Surface, world: World, offset: tuple[int, int], clock: float
    ) -> None:
        painter = self._painter
        rug = painter.picture("rug")
        for x, y in world.altars:
            middle = (x * TILE + TILE // 2 + offset[0], y * TILE + TILE // 2 + offset[1])
            screen.blit(rug, rug.get_rect(center=middle))
        self._pool.draw(screen, CENTER, offset, clock)
        things: list[tuple[Point, str, bool]] = []
        for niche in TemplePlan.niches():
            if niche.altar in world.altars:
                left, right = niche.keepsakes
                things.append((left, f"keep_{niche.god}", False))
                things.append((right, f"keep_{niche.god}", True))
                things.append((niche.statue, f"statue_{niche.god}", False))
                things.append((niche.altar, "altar", False))
        things += [(spot, "column", False) for spot in TemplePlan.columns()]
        for spot, name, mirrored in sorted(things, key=lambda thing: thing[0][1]):
            self._stand(screen, painter.picture(name, mirrored), spot, offset)
        for (x, y), god in world.altars.items() if self._sign is not None else ():
            sign = self._sign(f"{SIGN_PREFIX}{god}")
            middle = (x * TILE + TILE // 2 + offset[0], y * TILE + SIGN_DROP + offset[1])
            screen.blit(sign, sign.get_rect(center=middle))

    def _stand(
        self, screen: pygame.Surface, art: pygame.Surface, spot: Point, offset: tuple[int, int]
    ) -> None:
        left, top = spot[0] * TILE + offset[0], spot[1] * TILE + offset[1]
        screen.blit(art, self._painter.corner(art, left, top))
