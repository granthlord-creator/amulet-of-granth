"""
Classes or Structs:
    CoffinPlacer: Stands coffins along the walls of a finished floor.

Purpose:
    This module spreads coffins over the Crypts, so that searching them is part of every floor.
    They always lean against a wall and never close a passage.
    Which ones hold loot or a ghoul is decided later, when the floor is filled.

Description:
    CoffinPlacer looks for floor tiles below a wall whose other neighbours are all open.
    It takes a random share of them with some space in between.
    It uses only the given random stream, so it is safe to run on a worker.
"""

from __future__ import annotations

import random

import numpy as np

from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

SPACING = 3


class CoffinPlacer:
    def place(self, game_map: GameMap, rng: random.Random, amount: tuple[int, int]) -> None:
        if not amount[1]:
            return
        count = rng.randint(*amount)
        spots = self._spots(game_map)
        rng.shuffle(spots)
        chosen = list(game_map.coffins)
        goal = len(chosen) + count
        for x, y in spots:
            if len(chosen) >= goal:
                break
            if all(max(abs(x - a), abs(y - b)) >= SPACING for a, b in chosen):
                chosen.append((x, y))
                game_map.tiles[x, y] = TileType.FURNITURE
                game_map.prop[x, y] = PropType.COFFIN

    @staticmethod
    def _spots(game_map: GameMap) -> list[Point]:
        """Tiles right below a wall that everybody can still walk around."""
        tiles = game_map.tiles
        kept = {*game_map.loot_spots, *game_map.monster_spots}
        kept |= {point for point, _ in game_map.guest_spots}
        floor = (tiles == TileType.FLOOR) & ~game_map.reserved
        found: list[Point] = []
        for x, y in np.argwhere(floor).tolist():
            if not (2 <= x < game_map.width - 2 and 2 <= y < game_map.height - 2):
                continue
            open_around = floor[x - 1 : x + 2, y : y + 2].all()
            if open_around and tiles[x, y - 1] == TileType.WALL and (x, y) not in kept:
                found.append((x, y))
        return found
