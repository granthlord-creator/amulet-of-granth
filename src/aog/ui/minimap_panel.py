"""
Classes or Structs:
    MinimapPanel: Small overview of the explored floor in the top right corner.

Purpose:
    This module lets the player find the way back to stairs they have already seen.
    It marks stairs down and up, items, and every enemy currently in sight.
    With limited sight, it is the only place where the whole floor comes together.

Description:
    MinimapPanel paints terrain once per timeline revision into the plate given by its MapLayout.
    Markers are drawn on top each frame from the live world, so they are never stale.
    Only explored tiles and visible enemies are shown, but dwarves sense items anywhere.
"""

from __future__ import annotations

from collections.abc import Hashable

import numpy as np
import pygame

from aog.core.types import Point
from aog.ecs.world import World
from aog.systems.faith.constants import DAWN
from aog.rendering.constants import CHAMPION_BLUE
from aog.ui.constants import MINIMAP_PLATE
from aog.ui.map_layout import MapLayout
from aog.ui.portal_names import PORTAL_COLOR
from aog.ui.theme import UiTheme
from aog.ui.theme.constants import BODY, FAINT, GAIN, GLASS_LIFT, LOSS, NIGHT, OUTLINE, SAND, TIME

DOWN, UP = (255, 176, 64), TIME
UNAWARE = (236, 150, 150)


class MinimapPanel:
    def __init__(self, theme: UiTheme, plate: pygame.Rect = MINIMAP_PLATE) -> None:
        self._theme = theme
        self._plate = plate
        self._key: Hashable = None
        self._terrain: pygame.Surface | None = None

    def layout(self, world: World) -> MapLayout:
        return MapLayout.fit(self._plate, world.game_map.walkable.shape)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        explored: np.ndarray,
        revision: int,
        senses_items: bool = False,
    ) -> None:
        """Paint the map; a hero who senses treasure also sees items on unexplored ground."""
        self._theme.frames.plate(screen, self._plate)
        layout = self.layout(world)
        unit = layout.unit
        terrain = self._surface(world, explored, revision, unit)
        corner = terrain.get_rect(topleft=(layout.left, layout.top))
        screen.blit(terrain, corner)
        for spot in world.floor_items:
            if senses_items or explored[spot]:
                self._dot(screen, corner, unit, spot, SAND, 0)
        for spot, god in world.altars.items():
            if explored[spot]:
                self._dot(screen, corner, unit, spot, world.content.gods[god].color, 1)
        for spot in world.gold_piles:
            if world.game_map.walkable[spot] and (senses_items or explored[spot]):
                self._dot(screen, corner, unit, spot, SAND, 0)
        for spot in world.redcaps():
            self._dot(screen, corner, unit, spot, LOSS, 0)
        for spot, shop in world.shops.items():
            if explored[spot]:
                kind = world.content.shops.kinds[shop.kind]
                self._dot(screen, corner, unit, spot, kind.color, 2)
        for spot in world.portals:
            if explored[spot]:
                self._dot(screen, corner, unit, spot, PORTAL_COLOR, 2)
        game_map = world.game_map
        stairs = ((game_map.stairs_down, DOWN, True), (game_map.stairs_up, UP, False))
        for spot, color, down in stairs:
            if spot is not None and explored[spot]:
                self._stairs(screen, corner, unit, spot, color, down)
        daylight = DAWN in world.hero.status.buffs
        for monster in world.monsters():
            if daylight or world.spotted(monster):
                color = LOSS if monster.awareness.aware else UNAWARE
                champion = monster.monster is not None and monster.monster.champion is not None
                color = CHAMPION_BLUE if champion else color
                self._dot(
                    screen, corner, unit, monster.position.point, color, 2 if champion else 1
                )
        self._dot(screen, corner, unit, world.player.position.point, GAIN, 1)

    def _surface(
        self, world: World, explored: np.ndarray, revision: int, unit: int
    ) -> pygame.Surface:
        key = (revision, id(world), world.floor)
        if key == self._key and self._terrain is not None:
            return self._terrain
        walkable = world.game_map.walkable
        colors = np.empty((*walkable.shape, 3), dtype=np.uint8)
        colors[:] = NIGHT
        colors[explored & ~walkable] = GLASS_LIFT
        colors[explored & walkable] = FAINT
        colors[world.visible & walkable] = tuple((a + b) // 2 for a, b in zip(FAINT, BODY))
        small = pygame.surfarray.make_surface(colors)
        width, height = walkable.shape
        self._terrain = pygame.transform.scale(small, (width * unit, height * unit))
        self._key = key
        return self._terrain

    @staticmethod
    def _dot(
        screen: pygame.Surface,
        corner: pygame.Rect,
        unit: int,
        spot: Point,
        color: tuple[int, int, int],
        grow: int,
    ) -> None:
        rect = pygame.Rect(corner.x + spot[0] * unit, corner.y + spot[1] * unit, unit, unit)
        rect = rect.inflate(grow * 2, grow * 2)
        screen.fill(OUTLINE, rect.inflate(2, 2))
        screen.fill(color, rect)

    @staticmethod
    def _stairs(
        screen: pygame.Surface,
        corner: pygame.Rect,
        unit: int,
        spot: Point,
        color: tuple[int, int, int],
        down: bool,
    ) -> None:
        """An arrowhead that points down or up, clearly larger than one tile."""
        x = corner.x + spot[0] * unit + unit // 2
        y = corner.y + spot[1] * unit + unit // 2
        tip = 6 if down else -6
        shape = [(x - 6, y - tip // 2), (x + 6, y - tip // 2), (x, y + tip)]
        pygame.draw.polygon(screen, color, shape)
        pygame.draw.polygon(screen, OUTLINE, shape, 1)
