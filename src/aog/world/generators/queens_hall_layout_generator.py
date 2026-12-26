"""
Classes or Structs:
    QueensHallLayoutGenerator: Carves the hall at the bottom of the Crypts.

Purpose:
    This module builds the place where the funeral should have ended.
    Four coffins stand around a throne, and an open grave waits in front of it.
    The room is always the same, so it can be learned like a boss room.

Description:
    QueensHallLayoutGenerator is a Strategy with a fixed plan and a passage from the south.
    It writes the props itself, and the pillars stand close enough to always offer cover.
    The only monster place is at the foot of the throne, for whoever rules the hall.
"""

from __future__ import annotations

import random

from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

HALF_WIDTH, HALF_HEIGHT = 15, 10
PASSAGE_LENGTH = 7
CORNER_CUT = 4
PILLARS = (
    *((x, y) for x in (-11, 11) for y in (-6, -2, 2, 6)),
    *((x, y) for x in (-7, 7) for y in (-2, 5)),
    *((x, y) for x in (-3, 3) for y in (-6, 1, 5)),
)
COFFINS = ((-6, -5), (6, -5), (-6, 1), (6, 1))
CANDELABRA = ((-3, -9), (3, -9), (-3, 8), (3, 8))
THRONE = (0, -8)


class QueensHallLayoutGenerator(BaseLayoutGenerator):
    name = "queens_hall"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        cx, cy = game_map.width // 2, game_map.height // 2 - PASSAGE_LENGTH // 2
        for dx in range(-HALF_WIDTH, HALF_WIDTH + 1):
            for dy in range(-HALF_HEIGHT, HALF_HEIGHT + 1):
                if HALF_WIDTH - abs(dx) + HALF_HEIGHT - abs(dy) >= CORNER_CUT:
                    game_map.tiles[cx + dx, cy + dy] = TileType.FLOOR
        bottom = cy + HALF_HEIGHT
        game_map.tiles[cx - 1 : cx + 2, bottom + 1 : bottom + PASSAGE_LENGTH + 1] = TileType.FLOOR
        for dx, dy in PILLARS:
            game_map.tiles[cx + dx, cy + dy] = TileType.OBSTACLE
        for dx, dy in COFFINS:
            game_map.put_prop((cx + dx, cy + dy), PropType.ROYAL_COFFIN)
        for dx, dy in CANDELABRA:
            game_map.put_prop((cx + dx, cy + dy), PropType.CANDELABRUM)
        game_map.put_prop((cx + THRONE[0], cy + THRONE[1]), PropType.THRONE)
        game_map.put_prop((cx, cy - 3), PropType.ROYAL_GRAVE)
        for dx in (-2, -1, 1, 2):
            game_map.decor[cx + dx, cy - 8] = DecorType.ROSES
            game_map.decor[cx + dx, cy - 3] = DecorType.CANDLES if dx % 2 else DecorType.ROSES
        game_map.monster_spots.append((cx + THRONE[0], cy + THRONE[1] + 1))
        game_map.start = (cx, bottom + PASSAGE_LENGTH)
