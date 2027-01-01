"""
Classes or Structs:
    GoldPlacer: Scatters the gold of a finished floor.

Purpose:
    This module gives every floor its share of gold, a little more with every floor down.
    The piles lie off the direct way, so curiosity is what fills the purse.
    Nothing ever brings gold back, which keeps it scarce.

Description:
    GoldPlacer splits the floor's budget into a few piles and uses the LootSpotChooser.
    One pile lies in a closed coffin when the floor has one without a sleeper.
    It draws from a random stream of its own, so everything else on the floor stays as it was.
"""

from __future__ import annotations

import random

import numpy as np

from aog.content.shop_book import GoldBudget
from aog.core.types import Point
from aog.ecs.floor_state import FloorState
from aog.factories.loot_spot_chooser import LootSpotChooser
from aog.world.tile_type import TileType

UNEVEN = (2, 3, 4)


class GoldPlacer:
    def __init__(self, budget: GoldBudget) -> None:
        self._budget = budget
        self._chooser = LootSpotChooser()

    def place(self, floor: FloorState, number: int, rng: random.Random) -> None:
        budget, game_map = self._budget, floor.game_map
        usual = budget.base + budget.per_floor * number
        swing = rng.randint(100 - budget.swing_pct, 100 + budget.swing_pct)
        ground = self._chooser.order(game_map, self._ground(floor), rng)
        coffins = self._chooser.order(game_map, self._coffins(floor), rng)
        count = rng.choice(budget.piles)
        spots = [*coffins[-1:], *reversed(ground)][:count]
        floor.gold.update(zip(spots, self._split(usual * swing // 100, len(spots), rng)))

    @staticmethod
    def _split(total: int, count: int, rng: random.Random) -> list[int]:
        """Uneven piles that add up to exactly the total."""
        shares = [rng.choice(UNEVEN) for _ in range(count)]
        piles = [total * share // sum(shares) for share in shares]
        if piles:
            piles[0] += total - sum(piles)
        return piles

    @staticmethod
    def _ground(floor: FloorState) -> list[Point]:
        """Every free tile that can be walked to, special rooms included."""
        game_map = floor.game_map
        reached = game_map.distances_from(*game_map.start) < np.iinfo(np.int32).max
        open_ground = (game_map.tiles == TileType.FLOOR) & reached
        taken = {game_map.start, *floor.items, *floor.altars}
        spots = [(int(x), int(y)) for x, y in np.argwhere(open_ground)]
        return [spot for spot in spots if spot not in taken]

    @staticmethod
    def _coffins(floor: FloorState) -> list[Point]:
        asleep = {monster.position.point for monster in floor.monsters}
        reserved = floor.game_map.reserved
        return [
            spot
            for spot, content in floor.coffins.items()
            if not content and spot not in asleep and not reserved[spot]
        ]
