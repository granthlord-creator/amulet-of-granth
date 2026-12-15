"""
Classes or Structs:
    RegionPruner: Keeps only the largest connected open area of a map.

Purpose:
    This module guarantees that every floor tile can be reached from the start.
    Random layouts and vaults can leave cut-off pockets that would hide stairs or loot.
    Filling those pockets with wall removes the problem at its source.

Description:
    RegionPruner labels open regions with an eight-way flood fill and keeps the biggest.
    Obstacles that no longer touch the kept region become plain wall.
    Vault loot and monster spots that fell outside are dropped from the map's lists.
"""

from __future__ import annotations

import numpy as np

from aog.world.game_map import GameMap
from aog.world.tile_type import TileType


class RegionPruner:
    def prune(self, game_map: GameMap) -> None:
        open_tiles = game_map.tiles == TileType.FLOOR
        labels, best = self._label(game_map, open_tiles)
        game_map.tiles[(labels != best) & open_tiles] = TileType.WALL
        for x, y in zip(*np.nonzero(game_map.tiles == TileType.OBSTACLE)):
            if not np.any(labels[max(0, x - 1) : x + 2, max(0, y - 1) : y + 2] == best):
                game_map.tiles[x, y] = TileType.WALL
        floor = TileType.FLOOR
        game_map.loot_spots = [p for p in game_map.loot_spots if game_map.tiles[p] == floor]
        game_map.monster_spots = [p for p in game_map.monster_spots if game_map.tiles[p] == floor]

    @staticmethod
    def _label(game_map: GameMap, open_tiles: np.ndarray) -> tuple[np.ndarray, int]:
        labels = np.zeros(open_tiles.shape, dtype=np.int32)
        best, best_size, label = 0, 0, 0
        for x, y in zip(*np.nonzero(open_tiles)):
            if labels[x, y]:
                continue
            label += 1
            stack = [(x, y)]
            labels[x, y] = label
            size = 0
            while stack:
                cx, cy = stack.pop()
                size += 1
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = cx + dx, cy + dy
                        if game_map.in_bounds(nx, ny) and open_tiles[nx, ny] and not labels[nx, ny]:
                            labels[nx, ny] = label
                            stack.append((nx, ny))
            if size > best_size:
                best, best_size = label, size
        return labels, best
