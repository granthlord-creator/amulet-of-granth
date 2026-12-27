"""
Classes or Structs:
    TunnelsLayoutGenerator: Layout of twisting tunnels dug by random walkers.

Purpose:
    This module builds the Collapsed Tunnels layout.
    Narrow winding passages force fights in corridors.
    Occasional wider steps keep the tunnels from being only one tile wide.

Description:
    TunnelsLayoutGenerator is a BaseLayoutGenerator Strategy using a drunkard's walk.
    It digs until about thirty-eight percent of the map is open.
    Now and then the walker jumps to a random dug tile to start a new branch.
"""

from __future__ import annotations

import random

import numpy as np

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.tile_type import TileType


class TunnelsLayoutGenerator(BaseLayoutGenerator):
    name = "tunnels"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, height = game_map.width, game_map.height
        tiles = game_map.tiles
        target = int(width * height * 0.38)
        x, y = width // 2, height // 2
        dug = 0
        while dug < target:
            if rng.random() < 0.02:
                xs, ys = np.nonzero(tiles == TileType.FLOOR)
                if len(xs):
                    i = rng.randrange(len(xs))
                    x, y = int(xs[i]), int(ys[i])
            dx, dy = rng.choice(((1, 0), (-1, 0), (0, 1), (0, -1)))
            x = min(max(2, x + dx), width - 3)
            y = min(max(2, y + dy), height - 3)
            for ox, oy in ((0, 0), (1, 0), (0, 1)) if rng.random() < 0.3 else ((0, 0),):
                if tiles[x + ox, y + oy] == TileType.WALL:
                    tiles[x + ox, y + oy] = TileType.FLOOR
                    dug += 1
