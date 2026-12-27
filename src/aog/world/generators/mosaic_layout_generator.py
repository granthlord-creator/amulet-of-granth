"""
Classes or Structs:
    MosaicLayoutGenerator: Layout that splits a floor into uneven parts of different terrain.

Purpose:
    This module makes floors that mix styles instead of repeating one from wall to wall.
    A cave can lead into a pillared hall, and that into a court with a maze inside.
    Part sizes and neighbours change every time, so a floor is hard to predict.

Description:
    MosaicLayoutGenerator is a BaseLayoutGenerator Strategy using random binary space splits.
    Each part gets a region Strategy from RegionRegistry and random margins of solid rock.
    The largest part names the floor through the map's theme, and LevelGenerator joins the parts.
"""

from __future__ import annotations

import random

from aog.world.game_map import GameMap
from aog.world.generators.base_layout_generator import BaseLayoutGenerator
from aog.world.generators.regions import RegionBox, RegionRegistry

MIN_WIDTH, MIN_HEIGHT = 12, 10
STOP_AREA = 620
STOP_CHANCE = 0.3
EMPTY_CHANCE = 0.08


class MosaicLayoutGenerator(BaseLayoutGenerator):
    name = "mosaic"

    def __init__(self, regions: RegionRegistry | None = None) -> None:
        self._regions = regions or RegionRegistry()

    def carve(self, game_map: GameMap, rng: random.Random) -> None:
        boxes = self._split(rng, RegionBox(1, 1, game_map.width - 2, game_map.height - 2))
        boxes.sort(key=lambda box: -box.w * box.h)
        for i, (box, region) in enumerate(zip(boxes, self._regions.deal(rng, len(boxes)))):
            if i == 0:
                game_map.theme = region.name
            elif rng.random() < EMPTY_CHANCE:
                continue
            region.carve(game_map, rng, self._shrink(rng, box))

    def _split(self, rng: random.Random, box: RegionBox) -> list[RegionBox]:
        """Cut the box in two at a random place until the parts are small enough."""
        wide, tall = box.w >= MIN_WIDTH * 2, box.h >= MIN_HEIGHT * 2
        small = box.w * box.h <= STOP_AREA
        if not (wide or tall) or (small and rng.random() < STOP_CHANCE):
            return [box]
        if wide and (not tall or rng.random() < box.w / (box.w + box.h)):
            cut = rng.randint(MIN_WIDTH, box.w - MIN_WIDTH)
            parts = (
                RegionBox(box.x, box.y, cut, box.h),
                RegionBox(box.x + cut, box.y, box.w - cut, box.h),
            )
        else:
            cut = rng.randint(MIN_HEIGHT, box.h - MIN_HEIGHT)
            parts = (
                RegionBox(box.x, box.y, box.w, cut),
                RegionBox(box.x, box.y + cut, box.w, box.h - cut),
            )
        return self._split(rng, parts[0]) + self._split(rng, parts[1])

    @staticmethod
    def _shrink(rng: random.Random, box: RegionBox) -> RegionBox:
        """Uneven margins of one to three tiles keep neighbours from lining up."""
        left, top = rng.randint(1, 2), rng.randint(1, 2)
        right, bottom = rng.randint(0, 2), rng.randint(0, 1)
        return RegionBox(box.x + left, box.y + top, box.w - left - right, box.h - top - bottom)
