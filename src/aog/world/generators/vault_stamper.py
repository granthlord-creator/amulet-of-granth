"""
Classes or Structs:
    VaultStamper: Stamps the biome's hand-made vaults into open floor.

Purpose:
    This module adds the second generation pass, small themed set-pieces.
    Vaults bring loot spots, extra monsters, pillars, bones and ash.
    They make each floor feel hand-built even though the layout is random.

Description:
    VaultStamper picks one to three vaults allowed at this depth and may mirror each one.
    It tries random positions until the vault and a one-tile margin sit entirely on floor.
    Dollar and M cells are recorded on the map as loot and monster spots.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.biome_template import BiomeTemplate
from aog.content.content_registry import ContentRegistry
from aog.world.constants import VAULT_PLACEMENT_ATTEMPTS
from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType

CELL_TILES = {"#": TileType.WALL, "P": TileType.OBSTACLE}
CELL_DECOR = {"b": DecorType.BONES, "a": DecorType.ASH, "m": DecorType.MOSS}


class VaultStamper:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def stamp(
        self, game_map: GameMap, rng: random.Random, biome: BiomeTemplate, floor: int
    ) -> None:
        pool = [v for v in biome.vaults if self._content.vaults[v].min_floor <= floor]
        if not pool:
            return
        for _ in range(rng.randint(1, 3)):
            rows = list(self._content.vaults[rng.choice(pool)].rows)
            if rng.random() < 0.5:
                rows = [row[::-1] for row in rows]
            if rng.random() < 0.5:
                rows = rows[::-1]
            self._place(game_map, rng, rows)

    @staticmethod
    def _place(game_map: GameMap, rng: random.Random, rows: list[str]) -> None:
        vh, vw = len(rows), len(rows[0])
        for _ in range(VAULT_PLACEMENT_ATTEMPTS):
            x = rng.randint(2, game_map.width - vw - 3)
            y = rng.randint(2, game_map.height - vh - 3)
            if not np.all(game_map.tiles[x - 1 : x + vw + 1, y - 1 : y + vh + 1] == TileType.FLOOR):
                continue
            for j, row in enumerate(rows):
                for i, cell in enumerate(row):
                    tx, ty = x + i, y + j
                    game_map.tiles[tx, ty] = CELL_TILES.get(cell, TileType.FLOOR)
                    if cell == "$":
                        game_map.loot_spots.append((tx, ty))
                    elif cell == "M":
                        game_map.monster_spots.append((tx, ty))
                    elif cell in CELL_DECOR:
                        game_map.decor[tx, ty] = CELL_DECOR[cell]
            return
