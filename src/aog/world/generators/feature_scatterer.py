"""
Classes or Structs:
    FeatureScatterer: Scatters sight-blocking obstacles and cosmetic decor.

Purpose:
    This module breaks up open floor with the biome's pillars and decoration.
    Obstacles create cover and short sight lines, while decor adds atmosphere.
    It must never cut the map in two.

Description:
    FeatureScatterer only places an obstacle where all eight neighbours are open floor.
    With eight-way movement a lone obstacle can then never split a region.
    Tiles that get no obstacle may receive a random decor value from the biome.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.biome_template import BiomeTemplate
from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.tile_type import TileType


class FeatureScatterer:
    def scatter(
        self, game_map: GameMap, rng: random.Random, biome: BiomeTemplate, density: float
    ) -> None:
        tiles = game_map.tiles
        reserved = set(game_map.loot_spots) | set(game_map.monster_spots)
        reserved |= {point for point, _ in game_map.guest_spots}
        inner = tiles[2 : game_map.width - 2, 2 : game_map.height - 2]
        for x, y in (np.argwhere(inner == TileType.FLOOR) + 2).tolist():
            if (
                not game_map.reserved[x, y]
                and rng.random() < density
                and (x, y) not in reserved
                and np.all(tiles[x - 1 : x + 2, y - 1 : y + 2] == TileType.FLOOR)
            ):
                tiles[x, y] = TileType.OBSTACLE
            elif (
                game_map.decor[x, y] == DecorType.NONE
                and not game_map.reserved[x, y]
                and rng.random() < biome.decor_density
            ):
                game_map.decor[x, y] = rng.choice(biome.decor)
