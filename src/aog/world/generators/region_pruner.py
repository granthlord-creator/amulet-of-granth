"""
Classes or Structs:
    RegionPruner: Keeps only the largest connected open area of a map.

Purpose:
    This module guarantees that every floor tile can be reached from the start.
    Random layouts and vaults can leave cut-off pockets that would hide stairs or loot.
    Filling those pockets with wall removes the problem at its source.

Description:
    RegionPruner labels open regions with an eight-way flood fill and keeps the biggest.
    Obstacles that no longer touch the kept region become plain wall, except in hand-made rooms.
    Vault loot and monster spots that fell outside are dropped from the map's lists.
"""

from __future__ import annotations

import numpy as np

from aog.world.game_map import GameMap
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.tile_type import TileType

STANDING = (TileType.OBSTACLE, TileType.FURNITURE)


class RegionPruner:
    def prune(self, game_map: GameMap) -> None:
        open_tiles = game_map.tiles == TileType.FLOOR
        labels, sizes = ComponentLabeler.label(open_tiles)
        best = max(range(len(sizes)), key=lambda label: sizes[label])
        game_map.tiles[(labels != best) & open_tiles] = TileType.WALL
        for x, y in zip(*np.nonzero(np.isin(game_map.tiles, STANDING) & ~game_map.reserved)):
            if not np.any(labels[max(0, x - 1) : x + 2, max(0, y - 1) : y + 2] == best):
                game_map.tiles[x, y] = TileType.WALL
        floor = TileType.FLOOR
        game_map.loot_spots = [p for p in game_map.loot_spots if game_map.tiles[p] == floor]
        game_map.monster_spots = [p for p in game_map.monster_spots if game_map.tiles[p] == floor]
        game_map.guest_spots = [g for g in game_map.guest_spots if game_map.tiles[g[0]] == floor]
        game_map.lair_spots = [p for p in game_map.lair_spots if p in set(game_map.coffins)]
