"""
Classes or Structs:
    CatacombsLayoutGenerator: Carves narrow burial galleries with small tombs between them.

Purpose:
    This module gives the Crypts their tight halls, where it matters where something dies.
    Long galleries cross each other, and family tombs open off them.
    Wall niches break up the straight lines and give a little room to step aside.

Description:
    CatacombsLayoutGenerator is a Strategy that lays a loose grid of galleries.
    Each field of the grid gets a tomb with one or two doors, and some gallery parts are left out.
    The RegionConnector joins whatever ends up apart.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.carving import carve_rect
from aog.world.tile_type import TileType

COLUMN_GAPS = (12, 17)
ROW_GAPS = (10, 14)
GAP_CHANCE = 0.18
NICHE_CHANCE = 0.16
TOMB_CHANCE = 0.9
SECOND_DOOR_CHANCE = 0.5


class CatacombsLayoutGenerator(BaseLayoutGenerator):
    name = "catacombs"

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        columns = self._lines(rng, game_map.width, COLUMN_GAPS)
        rows = self._lines(rng, game_map.height, ROW_GAPS)
        for i, x in enumerate(columns):
            for top, bottom in zip(rows, rows[1:]):
                if i == 0 or rng.random() >= GAP_CHANCE:
                    carve_rect(game_map, x, top, rng.choice((1, 2, 2)), bottom - top + 1)
        for j, y in enumerate(rows):
            for left, right in zip(columns, columns[1:]):
                if j == 0 or rng.random() >= GAP_CHANCE:
                    carve_rect(game_map, left, y, right - left + 1, rng.choice((1, 2, 2)))
                    self._niches(game_map, rng, left, right, y)
        for left, right in zip(columns, columns[1:]):
            for top, bottom in zip(rows, rows[1:]):
                if rng.random() < TOMB_CHANCE:
                    self._tomb(game_map, rng, left + 3, top + 3, right - 2, bottom - 2)

    @staticmethod
    def _lines(rng: random.Random, length: int, gaps: tuple[int, int]) -> list[int]:
        """Places of the galleries, unevenly spaced from one edge to the other."""
        lines = [2]
        while lines[-1] + gaps[0] < length - 4:
            lines.append(min(lines[-1] + rng.randint(*gaps), length - 4))
        return lines

    @staticmethod
    def _niches(game_map: GameMap, rng: random.Random, left: int, right: int, y: int) -> None:
        for x in range(left + 3, right - 1):
            if y > 2 and rng.random() < NICHE_CHANCE:
                game_map.tiles[x, y - 1] = TileType.FLOOR

    @staticmethod
    def _tomb(
        game_map: GameMap, rng: random.Random, left: int, top: int, right: int, bottom: int
    ) -> None:
        """A small chamber whose doors break through to the galleries around it."""
        width, height = right - left + 1, bottom - top + 1
        if width < 4 or height < 3:
            return
        carve_rect(game_map, left, top, width, height)
        doors = [
            (left + rng.randrange(1, width - 1), top - 1),
            (left + rng.randrange(1, width - 1), bottom + 1),
            (left - 1, top + rng.randrange(height)),
            (right + 1, top + rng.randrange(height)),
        ]
        for door in rng.sample(doors, 2 if rng.random() < SECOND_DOOR_CHANCE else 1):
            game_map.tiles[door] = TileType.FLOOR
