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
from aog.world.game_map import GameMap
from aog.world.generators.set_piece_legend import SetPieceLegend
from aog.world.tile_type import TileType

LAIR, GUEST = "G", "N"


class VaultStamper:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def stamp(
        self, game_map: GameMap, rng: random.Random, biome: BiomeTemplate, floor: int
    ) -> None:
        pool = [v for v in biome.vaults if self._content.vaults[v].min_floor <= floor]
        if not pool:
            return
        for _ in range(rng.randint(*biome.vault_count)):
            vault = self._content.vaults[rng.choice(pool)]
            rows = list(vault.rows)
            if rng.random() < 0.5:
                rows = [row[::-1] for row in rows]
            if rng.random() < 0.5 and not vault.upright:
                rows = rows[::-1]
            placed = self._place(game_map, rng, rows, vault.guests)
            if placed and vault.unique:
                pool.remove(vault.key)

    @staticmethod
    def _place(
        game_map: GameMap, rng: random.Random, rows: list[str], guests: tuple[str, ...]
    ) -> bool:
        """Stamp the rows on open ground; False when no place is big enough."""
        vh, vw = len(rows), len(rows[0])
        for _ in range(VAULT_PLACEMENT_ATTEMPTS):
            x = rng.randint(2, game_map.width - vw - 3)
            y = rng.randint(2, game_map.height - vh - 3)
            room = slice(x - 1, x + vw + 1), slice(y - 1, y + vh + 1)
            if not np.all((game_map.tiles[room] == TileType.FLOOR) & ~game_map.reserved[room]):
                continue
            waiting = list(guests)
            for j, row in enumerate(rows):
                for i, cell in enumerate(row):
                    tx, ty = x + i, y + j
                    SetPieceLegend.put(game_map, (tx, ty), cell)
                    if cell == LAIR:
                        game_map.lair_spots.append((tx, ty))
                    elif cell == GUEST and waiting:
                        game_map.guest_spots.append(((tx, ty), waiting.pop(0)))
                    elif cell == "$":
                        game_map.loot_spots.append((tx, ty))
                    elif cell == "M":
                        game_map.monster_spots.append((tx, ty))
            return True
        return False
