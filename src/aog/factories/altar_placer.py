"""
Classes or Structs:
    AltarPlacer: Puts altars on random free tiles of a finished floor.

Purpose:
    This module puts the altars that a floor should have on its map.
    They can stand anywhere the hero can walk, so finding one is luck.
    Nothing else on the floor moves because of them.

Description:
    AltarPlacer is called by the DungeonFactory after a floor has been filled.
    It is given a random stream of its own, so everything else stays exactly as it was.
    Stairs, items, monsters and hand-made rooms are left alone.
"""

from __future__ import annotations

import random

import numpy as np

from aog.core.types import Point
from aog.ecs.floor_state import FloorState
from aog.world.tile_type import TileType


class AltarPlacer:
    @classmethod
    def place(cls, floor: FloorState, gods: tuple[str, ...], rng: random.Random) -> None:
        if not gods:
            return
        spots = cls._spots(floor)
        for spot, god in zip(rng.sample(spots, min(len(gods), len(spots))), gods):
            floor.altars[spot] = god

    @staticmethod
    def _spots(floor: FloorState) -> list[Point]:
        """Empty ground that can be walked to."""
        game_map = floor.game_map
        ground = game_map.common & (game_map.tiles == TileType.FLOOR)
        reached = game_map.distances_from(*game_map.start) < np.iinfo(np.int32).max
        taken = {game_map.start, *floor.items, *(m.position.point for m in floor.monsters)}
        spots = [(int(x), int(y)) for x, y in np.argwhere(ground & reached)]
        return [spot for spot in spots if spot not in taken]
