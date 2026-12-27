"""
Classes or Structs:
    LootSpotChooser: Decides where on a floor loose loot would be worth the walk.

Purpose:
    This module rewards players who leave the direct way to the stairs.
    Side rooms and dead ends used to hold no more than the corridor beside the route.
    Nothing is certain, so a dead end is a good bet and not a promise.

Description:
    LootSpotChooser is a Strategy that weighs each place by the detour that it asks for.
    Places inside corridors weigh little, because loot there is found without looking.
    It draws from the given random stream, so the same seed always gives the same order.
"""

from __future__ import annotations

import random

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

from aog.core.types import Point
from aog.world.game_map import GameMap

FARTHEST = 40
FAR_AWAY = 10**9
CORRIDOR_SHARE = 0.15
CORRIDOR_WAYS = (2, 3)


class LootSpotChooser:
    def order(self, game_map: GameMap, places: list[Point], rng: random.Random) -> list[Point]:
        """The places in a random order that favours long detours, with the best one last."""
        weights = self._weights(game_map)
        return sorted(places, key=lambda place: rng.random() ** (1 / weights[place]))

    @classmethod
    def _weights(cls, game_map: GameMap) -> np.ndarray:
        """How attractive every tile is; a coffin counts as the best tile beside it."""
        open_ground = game_map.walkable
        around = sliding_window_view(np.pad(open_ground, 1), (3, 3))
        detours = np.pad(cls._detours(game_map), 1, constant_values=FAR_AWAY)
        detour = sliding_window_view(detours, (3, 3)).min(axis=(2, 3))
        weights = 1.0 + np.clip(detour, 0, FARTHEST)
        corridor = open_ground & np.isin(around.sum(axis=(2, 3)) - 1, CORRIDOR_WAYS)
        weights[corridor] *= CORRIDOR_SHARE
        return weights

    @staticmethod
    def _detours(game_map: GameMap) -> np.ndarray:
        """Extra steps that a visit adds to the way from the arrival point to the stairs."""
        out = game_map.distances_from(*game_map.start).astype(np.int64)
        if game_map.stairs_down is None:
            return out // 2
        back = game_map.distances_from(*game_map.stairs_down).astype(np.int64)
        return (out + back - out[game_map.stairs_down]) // 2
