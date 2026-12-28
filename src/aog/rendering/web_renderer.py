"""
Classes or Structs:
    WebRenderer: Draws the webs that slow the hero.

Purpose:
    This module makes a real web look different from the old cobwebs in the corners.
    It is dense and bright and fills its whole tile, so nobody walks into it by mistake.
    It does not pulse, because it is a thing in the way and not a spell.

Description:
    WebRenderer paints one picture on the small pixel canvas and keeps it, like a Flyweight.
    Every second tile shows it mirrored, so a wider web does not look like a grid.
    The draw method returns the zones it has drawn, and the ZoneRenderer leaves those out.
"""

from __future__ import annotations

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE
from aog.rendering.sprites.pixel_canvas import canvas
from aog.systems.crafts.constants import WEB
from aog.systems.webs.constants import WEB_COLOR

HAZE = 46
SPOKES = ((0, 0), (8, 0), (15, 0), (15, 8), (15, 15), (7, 15), (0, 15), (0, 7))
RINGS = (0.35, 0.65, 0.95)


class WebRenderer:
    def __init__(self) -> None:
        self._art: tuple[pygame.Surface, pygame.Surface] | None = None

    def draw(self, screen: pygame.Surface, world: World, offset: tuple[int, int]) -> set[int]:
        found: set[int] = set()
        for zone in world.zones:
            if zone.effect_key != WEB:
                continue
            found.add(zone.zid)
            for x, y in zone.tiles:
                if world.visible[x, y]:
                    art = self._pictures()[(x + y) % 2]
                    screen.blit(art, (x * TILE + offset[0], y * TILE + offset[1]))
        return found

    def _pictures(self) -> tuple[pygame.Surface, pygame.Surface]:
        if self._art is None:
            art = pygame.transform.scale(self._paint(), (TILE, TILE))
            self._art = art, pygame.transform.flip(art, True, False)
        return self._art

    @staticmethod
    def _paint() -> pygame.Surface:
        s, middle = canvas(), (7, 8)
        s.fill((*WEB_COLOR, HAZE))
        for spoke in SPOKES:
            pygame.draw.line(s, (*WEB_COLOR, 210), middle, spoke)
        for ring in RINGS:
            points = [
                (
                    round(middle[0] + (x - middle[0]) * ring),
                    round(middle[1] + (y - middle[1]) * ring),
                )
                for x, y in SPOKES
            ]
            pygame.draw.lines(s, (*WEB_COLOR, 160), True, points)
        return s
