"""
Classes or Structs:
    ZoneRenderer: Tints the tiles covered by lingering ground effects.

Purpose:
    This module shows where grasping hands, flames or frost cover the floor.
    The player must see a zone to avoid walking into it or to lure monsters through it.
    A gentle pulse marks the tiles as dangerous rather than as part of the map.

Description:
    ZoneRenderer reads World.zones and fills each visible covered tile with a translucent colour.
    One shared tile surface is refilled per zone to keep drawing cheap.
    It runs on the main thread and only reads the world.
"""

from __future__ import annotations

import math
from collections.abc import Collection

import pygame

from aog.ecs.world import World
from aog.rendering.constants import TILE

BASE_ALPHA = 70
PULSE_ALPHA = 40
PULSE_RATE = 3.0
# With lighting on, light and particles mark the zone too, so the tint can be softer.
LIT_SHARE = 0.55


class ZoneRenderer:
    def __init__(self) -> None:
        self._tile = pygame.Surface((TILE, TILE), pygame.SRCALPHA)

    def draw(
        self,
        screen: pygame.Surface,
        world: World,
        offset: tuple[int, int],
        clock: float,
        lit: bool = False,
        drawn: Collection[int] = (),
    ) -> None:
        """Tint the tiles of every zone, except the ones that have a drawing of their own."""
        for zone in world.zones:
            if zone.zid in drawn:
                continue
            alpha = BASE_ALPHA + int(PULSE_ALPHA * (0.5 + 0.5 * math.sin(clock * PULSE_RATE)))
            self._tile.fill((*zone.color, int(alpha * LIT_SHARE) if lit else alpha))
            for x, y in zone.tiles:
                if world.game_map.in_bounds(x, y) and world.visible[x, y]:
                    screen.blit(self._tile, (x * TILE + offset[0], y * TILE + offset[1]))
