"""
Classes or Structs:
    ThemeAreaPlacer: Turns one part of a finished floor into a small place with its own look.

Purpose:
    This module gives an ordinary floor one corner that belongs to somebody.
    The new ground and walls end in straight lines, so the player sees where it begins.
    The area lies away from the arrival point, so nobody walks into it by accident.

Description:
    ThemeAreaPlacer rates every box of a fixed size by how much open floor it holds.
    It takes one of the best, repaints its largest joined part and swaps the furniture.
    Passages stay open, because the Furnisher only adds things that never block a way.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.furnishing_template import FurnishingTemplate
from aog.world.decor_type import DecorType
from aog.world.game_map import GameMap
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.generators.furnisher import Furnisher
from aog.world.prop_type import PropType
from aog.world.tile_type import TileType

WIDTH, HEIGHT = 15, 11
LEAST_GROUND = 45
AWAY = 24
CHOICES = 60
SHORTLIST = 6
GROUPS, LOOSE = (3, 4), (3, 5)
CLEARED_DECOR = (DecorType.COBWEB, DecorType.MOSS, DecorType.BEDROLL)


class ThemeAreaPlacer:
    def __init__(self) -> None:
        self._furnisher = Furnisher()

    def place(
        self,
        game_map: GameMap,
        rng: random.Random,
        biome_index: int,
        furnishing: FurnishingTemplate | None,
        floor: int,
    ) -> bool:
        """Repaint the best part of the floor; False when no part is large enough."""
        found = self._candidates(game_map)
        if not found:
            return False
        area = rng.choice(found[:SHORTLIST])
        self._clear(game_map, area)
        self._paint(game_map, area, biome_index)
        if furnishing is not None:
            self._furnish(game_map, rng, area, furnishing, floor)
        game_map.finalize()
        ground = np.argwhere(area & (game_map.tiles == TileType.FLOOR) & (game_map.decor == 0))
        game_map.area_ground = [(int(x), int(y)) for x, y in ground]
        return True

    @staticmethod
    def _candidates(game_map: GameMap) -> list[np.ndarray]:
        """Masks of possible areas, the largest first."""
        dist = game_map.distances_from(*game_map.start)
        near = game_map.walkable & (dist < AWAY)
        ground = (game_map.tiles != TileType.WALL) & ~game_map.reserved & ~near
        total = np.pad(ground.astype(np.int64).cumsum(axis=0).cumsum(axis=1), ((1, 0), (1, 0)))
        sums = total[WIDTH:, HEIGHT:] - total[:-WIDTH, HEIGHT:]
        sums = sums - total[WIDTH:, :-HEIGHT] + total[:-WIDTH, :-HEIGHT]
        found: list[tuple[int, np.ndarray]] = []
        for index in np.argsort(-sums.ravel(), kind="stable")[:CHOICES]:
            left, top = divmod(int(index), sums.shape[1])
            box = np.zeros_like(ground)
            box[left : left + WIDTH, top : top + HEIGHT] = True
            labels, sizes = ComponentLabeler.label(ground & box)
            if not sizes:
                continue
            best = max(range(len(sizes)), key=lambda label: sizes[label])
            if sizes[best] >= LEAST_GROUND:
                found.append((sizes[best], labels == best))
        found.sort(key=lambda entry: -entry[0])
        return [area for _, area in found]

    @staticmethod
    def _clear(game_map: GameMap, area: np.ndarray) -> None:
        """Carry out what the old inhabitants left; hand-made pieces stay."""
        household = area & (game_map.tiles == TileType.FURNITURE)
        household &= game_map.prop >= PropType.CRATE
        game_map.tiles[household] = TileType.FLOOR
        game_map.prop[household] = 0
        game_map.decor[area & np.isin(game_map.decor, CLEARED_DECOR)] = 0

    @staticmethod
    def _paint(game_map: GameMap, area: np.ndarray, biome_index: int) -> None:
        game_map.biome[area] = biome_index
        grown = np.pad(area, 1)
        near = np.zeros_like(area)
        for dx in (0, 1, 2):
            for dy in (0, 1, 2):
                near |= grown[dx : dx + area.shape[0], dy : dy + area.shape[1]]
        game_map.biome[near & (game_map.tiles == TileType.WALL)] = biome_index

    def _furnish(
        self,
        game_map: GameMap,
        rng: random.Random,
        area: np.ndarray,
        furnishing: FurnishingTemplate,
        floor: int,
    ) -> None:
        """Put a few of the theme's own things inside, and leave the rest of the floor alone."""
        closed = game_map.reserved
        game_map.reserved = closed | ~area
        for stairs in (game_map.stairs_down, game_map.stairs_up):
            if stairs is not None:
                x, y = stairs
                game_map.reserved[max(0, x - 1) : x + 2, max(0, y - 1) : y + 2] = True
        small = FurnishingTemplate(furnishing.groups, furnishing.loose, GROUPS, LOOSE)
        self._furnisher.furnish(game_map, rng, small, floor)
        game_map.reserved = closed
