"""
Classes or Structs:
    Furnisher: Puts everyday things along the walls of a finished floor.

Purpose:
    This module makes the halls look as if somebody lives or works in them.
    Small groups tell where people slept, ate or prayed, and single things fill the gaps.
    Furniture may block a tile but never a way, so no floor is ever cut in two.

Description:
    Furnisher reads the FurnishingTemplate of the biome and tries wall spots in random order.
    A group needs clear floor on both sides and in front, and groups come from a shuffled bag.
    Reserved rooms, loot and monster spots are left alone, and only the given stream is used.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.furnishing_template import FurnishingGroup, FurnishingTemplate
from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.generators.set_piece_legend import SetPieceLegend
from aog.world.tile_type import TileType

GROUP_SPACING, LOOSE_SPACING = 8, 4
EMPTY = "."


class Furnisher:
    def furnish(
        self, game_map: GameMap, rng: random.Random, template: FurnishingTemplate, floor: int
    ) -> None:
        kept = {*game_map.loot_spots, *game_map.monster_spots}
        kept |= {point for point, _ in game_map.guest_spots}
        spots = [(int(x), int(y)) for x, y in np.argwhere(self._free(game_map))]
        rng.shuffle(spots)
        used: list[Point] = []
        groups = [group for group in template.groups if group.min_floor <= floor]
        goal = rng.randint(*template.group_count)
        self._place_groups(game_map, rng, groups, goal, spots, kept, used)
        self._place_loose(game_map, rng, template, spots, kept, used)

    @staticmethod
    def _free(game_map: GameMap) -> np.ndarray:
        """Bare floor outside the hand-made rooms."""
        return (game_map.tiles == TileType.FLOOR) & (game_map.decor == 0) & ~game_map.reserved

    @staticmethod
    def _clear(used: list[Point], x: int, y: int, spacing: int) -> bool:
        return all(abs(x - a) + abs(y - b) >= spacing for a, b in used)

    def _place_groups(
        self,
        game_map: GameMap,
        rng: random.Random,
        groups: list[FurnishingGroup],
        goal: int,
        spots: list[Point],
        kept: set[Point],
        used: list[Point],
    ) -> None:
        bag: list[FurnishingGroup] = []
        for x, y in spots:
            if len(used) >= goal:
                return
            if not bag:
                bag = rng.sample(groups, len(groups))
            rows = bag[-1].rows
            if self._clear(used, x, y, GROUP_SPACING) and self._fits(game_map, x, y, rows, kept):
                used.append((x, y))
                bag.pop()
                for j, row in enumerate(rows):
                    for i, cell in enumerate(row):
                        if cell != EMPTY:
                            SetPieceLegend.put(game_map, (x + i, y + j), cell)

    @staticmethod
    def _fits(
        game_map: GameMap, x: int, y: int, rows: tuple[str, ...], kept: set[Point]
    ) -> bool:
        """Against a wall, with a free tile on each side and a free row in front."""
        width, height = len(rows[0]), len(rows)
        if x < 1 or y < 1 or x + width >= game_map.width or y + height >= game_map.height:
            return False
        room = slice(x - 1, x + width + 1), slice(y, y + height + 1)
        return bool(
            (game_map.tiles[x : x + width, y - 1] == TileType.WALL).all()
            and (game_map.tiles[room] == TileType.FLOOR).all()
            and not game_map.reserved[room].any()
            and not any(
                (i, j) in kept for i in range(x, x + width) for j in range(y, y + height)
            )
        )

    def _place_loose(
        self,
        game_map: GameMap,
        rng: random.Random,
        template: FurnishingTemplate,
        spots: list[Point],
        kept: set[Point],
        used: list[Point],
    ) -> None:
        left = rng.randint(*template.loose_count)
        for x, y in spots:
            if not left:
                return
            free = not game_map.decor[x, y] and (x, y) not in kept
            if free and self._clear(used, x, y, LOOSE_SPACING) and self._by_wall(game_map, x, y):
                used.append((x, y))
                left -= 1
                SetPieceLegend.put(game_map, (x, y), rng.choice(template.loose))

    @staticmethod
    def _by_wall(game_map: GameMap, x: int, y: int) -> bool:
        """Beside one straight wall or in a clean corner, with open floor everywhere else."""
        around = game_map.tiles[x - 1 : x + 2, y - 1 : y + 2]
        if around.shape != (3, 3):
            return False
        wall = around == TileType.WALL
        sides = sum(bool(s.all()) for s in (wall[0], wall[2], wall[:, 0], wall[:, 2]))
        floor = int((around == TileType.FLOOR).sum())
        return (sides, floor) in ((1, 6), (2, 4)) and bool(wall.sum() + floor == 9)
