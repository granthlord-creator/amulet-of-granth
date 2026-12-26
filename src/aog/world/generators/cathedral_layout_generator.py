"""
Classes or Structs:
    CathedralLayoutGenerator: Carves a church under the earth with a nave and side chapels.

Purpose:
    This module gives the Crypts their great spaces after the narrow tombs.
    Pillars line the nave, pews fill it, and an altar stands at its end.
    Side chapels with single doors offer cover and a place to be cornered.

Description:
    CathedralLayoutGenerator is a Strategy that draws a cross of nave and transept.
    The apse closes one end with a half circle, and either end may hold it.
    Props are written into the map at once, because the nave and its furniture belong together.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.carving import carve_rect
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

MARGIN = 5
HALF_NAVE = 6
PILLAR_ROW = 4
PILLAR_STEP = 4
CHAPEL_CHANCE = 0.88
SECOND_DOOR_CHANCE = 0.3
PEW_CHANCE = 0.8
MOURNER_CHANCE = 0.55


class CathedralLayoutGenerator(BaseLayoutGenerator):
    name = "cathedral"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        width, middle = game_map.width, game_map.height // 2
        left, right = MARGIN + HALF_NAVE, width - MARGIN - HALF_NAVE
        carve_rect(game_map, left, middle - HALF_NAVE, right - left, HALF_NAVE * 2 + 1)
        west = rng.random() < 0.5
        self._apse(game_map, left if west else right - 1, middle)
        crossing = left + (right - left) * (1 if west else 2) // 3
        carve_rect(game_map, crossing - 4, 3, 9, game_map.height - 6)
        for x in range(left + 2, right - 1, PILLAR_STEP):
            if abs(x - crossing) > 4:
                for side in (-PILLAR_ROW, PILLAR_ROW):
                    game_map.tiles[x, middle + side] = TileType.OBSTACLE
        self._pews(game_map, rng, left, right, middle, crossing, west)
        self._altar(game_map, left - 2 if west else right + 1, middle)
        self._chapels(game_map, rng, crossing, middle)

    @staticmethod
    def _apse(game_map: GameMap, x: int, middle: int) -> None:
        for dx in range(-HALF_NAVE, HALF_NAVE + 1):
            for dy in range(-HALF_NAVE, HALF_NAVE + 1):
                if dx * dx + dy * dy <= HALF_NAVE * HALF_NAVE + 2:
                    game_map.tiles[x + dx, middle + dy] = TileType.FLOOR

    @staticmethod
    def _altar(game_map: GameMap, x: int, middle: int) -> None:
        for dy, prop in (
            (-2, PropType.CANDELABRUM),
            (0, PropType.ALTAR),
            (2, PropType.CANDELABRUM),
        ):
            game_map.put_prop((x, middle + dy), prop)

    @staticmethod
    def _pews(
        game_map: GameMap,
        rng: random.Random,
        left: int,
        right: int,
        middle: int,
        crossing: int,
        west: bool,
    ) -> None:
        """Broken rows of pews on the long side of the nave, with an aisle in the middle."""
        first, last = (crossing + 7, right - 4) if west else (left + 4, crossing - 6)
        for x in range(first, last, 3):
            for dy in (-2, 2):
                if rng.random() < PEW_CHANCE:
                    seated = rng.random() < MOURNER_CHANCE
                    prop = PropType.PEW_MOURNER if seated else PropType.PEW
                    game_map.put_prop((x, middle + dy), prop)

    @staticmethod
    def _chapels(game_map: GameMap, rng: random.Random, crossing: int, middle: int) -> None:
        for above in (True, False):
            x = MARGIN
            while x + 7 < game_map.width - MARGIN:
                wide, deep = rng.randint(5, 8), rng.randint(5, 9)
                apart = x > crossing + 5 or x + wide < crossing - 5
                if apart and rng.random() < CHAPEL_CHANCE:
                    y = middle - HALF_NAVE - 1 - deep if above else middle + HALF_NAVE + 2
                    carve_rect(game_map, x, y, wide, deep)
                    wall = middle - HALF_NAVE - 1 if above else middle + HALF_NAVE + 1
                    doors = 2 if rng.random() < SECOND_DOOR_CHANCE else 1
                    for door in rng.sample(range(x + 1, x + wide - 1), doors):
                        game_map.tiles[door, wall] = TileType.FLOOR
                x += wide + 1
