"""
Classes or Structs:
    RegionConnector: Joins separate areas of a floor with varied passages.

Purpose:
    This module makes sure every part of a mixed floor can be reached.
    Passages differ in shape, so walking between areas does not always feel the same.
    Loops are not its concern, because the LoopDigger adds them once the floor is whole.

Description:
    RegionConnector labels the open areas and links the smallest to its nearest neighbour.
    Each link picks a straight, bent, wandering or wide style from the floor's seeded stream.
    Tiny leftovers are ignored here because the RegionPruner fills them in later.
"""

from __future__ import annotations

import random

import numpy as np

from aog.core.types import Point
from aog.world.game_map import GameMap
from aog.world.generators.carving import carve_corridor
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.tile_type import TileType

MIN_AREA = 6
MAX_LINKS = 60
SAMPLE = 90
WANDER = 0.35


class RegionConnector:
    def connect(self, game_map: GameMap, rng: random.Random) -> None:
        """Link every sizeable area to the rest."""
        for _ in range(MAX_LINKS):
            labels, sizes = ComponentLabeler.label(game_map.tiles == TileType.FLOOR)
            areas = [i for i, size in enumerate(sizes) if size >= MIN_AREA]
            if len(areas) <= 1:
                break
            smallest = min(areas, key=lambda i: (sizes[i], i))
            others = np.isin(labels, [i for i in areas if i != smallest])
            start, end = self._nearest(rng, labels == smallest, others)
            self.link(game_map, rng, start, end)

    @staticmethod
    def _nearest(
        rng: random.Random, area: np.ndarray, others: np.ndarray
    ) -> tuple[Point, Point]:
        """A close pair of tiles; sampling keeps it quick and a little unpredictable."""
        first = np.argwhere(area).astype(np.int16)
        second = np.argwhere(others).astype(np.int16)
        if len(first) > SAMPLE:
            first = first[sorted(rng.sample(range(len(first)), SAMPLE))]
        across = np.abs(first[:, 0, None] - second[None, :, 0])
        gaps = across + np.abs(first[:, 1, None] - second[None, :, 1])
        i, j = np.unravel_index(int(gaps.argmin()), gaps.shape)
        a, b = first[i], second[j]
        return (int(a[0]), int(a[1])), (int(b[0]), int(b[1]))

    def link(self, game_map: GameMap, rng: random.Random, a: Point, b: Point) -> None:
        style = rng.choices(("bent", "wander", "wide"), (4, 4, 2))[0]
        if style == "bent":
            carve_corridor(game_map, rng, a, b)
        else:
            self._walk(game_map, rng, a, b, wide=style == "wide")

    @staticmethod
    def _walk(game_map: GameMap, rng: random.Random, a: Point, b: Point, wide: bool) -> None:
        """Step towards the goal one tile at a time, straying sideways now and then."""
        x, y = a
        while (x, y) != b:
            dx, dy = b[0] - x, b[1] - y
            sideways = rng.random() < WANDER and abs(dx) + abs(dy) > 3
            if (abs(dx) >= abs(dy)) != sideways:
                x += (dx > 0) - (dx < 0) or rng.choice((-1, 1))
            else:
                y += (dy > 0) - (dy < 0) or rng.choice((-1, 1))
            x = min(max(1, x), game_map.width - 2)
            y = min(max(1, y), game_map.height - 2)
            game_map.tiles[x, y] = TileType.FLOOR
            if wide and x + 1 < game_map.width - 1:
                game_map.tiles[x + 1, y] = TileType.FLOOR
