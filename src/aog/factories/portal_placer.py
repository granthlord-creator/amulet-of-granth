"""
Classes or Structs:
    PortalPlacer: Puts the permanent portal to the temple on its floor.

Purpose:
    This module makes sure that every run has exactly one way into the temple.
    The portal stands on one floor of the deep Dungeon, always where the hero can walk.
    Nothing else on that floor moves because of it.

Description:
    PortalPlacer is called by the DungeonFactory as the very last step of a floor.
    It draws the floor and the spot from random streams of their own.
    The spot is free open ground, so nobody has to stand in the portal to pick up an item.
"""

from __future__ import annotations

import numpy as np

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry
from aog.content.places import TEMPLE
from aog.core.types import Point
from aog.ecs.floor_state import FloorState
from aog.world.tile_type import TileType

OPEN_SIDES = 9


class PortalPlacer:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def temple_floor(self, seed: int) -> int:
        """The one floor of this run that has the portal to the temple."""
        first, last = self._content.temple_floors
        floors = [n for n in range(first, last + 1) if not self._content.boss_on(n)]
        return derive_rng(seed, "temple").choice(floors)

    def place(self, floor: FloorState, seed: int, number: int) -> None:
        if number != self.temple_floor(seed):
            return
        spots = self._spots(floor)
        floor.portals[derive_rng(seed, "portal").choice(spots)] = TEMPLE

    @staticmethod
    def _spots(floor: FloorState) -> list[Point]:
        """Free ground that can be walked to, with open floor all around where possible."""
        game_map = floor.game_map
        ground = game_map.common & (game_map.tiles == TileType.FLOOR)
        reached = game_map.distances_from(*game_map.start) < np.iinfo(np.int32).max
        taken = {game_map.start, *floor.items, *floor.altars, *floor.gold}
        taken |= {monster.position.point for monster in floor.monsters}
        found = [(int(x), int(y)) for x, y in np.argwhere(ground & reached)]
        free = [spot for spot in found if spot not in taken]
        walk = game_map.walkable
        wide = [
            (x, y) for x, y in free if walk[x - 1 : x + 2, y - 1 : y + 2].sum() == OPEN_SIDES
        ]
        return wide or free
