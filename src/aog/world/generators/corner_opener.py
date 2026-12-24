"""
Classes or Structs:
    CornerOpener: Widens passages that only lead through the corner between two walls.

Purpose:
    This module makes sure that no part of a floor hides behind a corner gap.
    Heroes can slip diagonally between two walls, but nobody can see that there is a way.
    A run once seemed to have no stairs down because of such a gap.

Description:
    CornerOpener labels the areas that are joined side by side, without diagonal steps.
    Wherever two different areas touch at a corner, it opens one of the two walls between them.
    It uses no random numbers, and gaps inside one area stay as they are.
"""

from __future__ import annotations

import numpy as np

from aog.world.game_map import GameMap
from aog.world.generators.component_labeler import ComponentLabeler
from aog.world.tile_type import TileType


class CornerOpener:
    def open(self, game_map: GameMap) -> None:
        """Open gaps until every pair of touching areas has a passage that can be seen."""
        while self._open_one_gap(game_map.tiles):
            pass

    @staticmethod
    def _open_one_gap(tiles: np.ndarray) -> bool:
        labels, sizes = ComponentLabeler.label(tiles == TileType.FLOOR, corners=False)
        if len(sizes) <= 2:
            return False
        falling = (labels[:-1, :-1], labels[1:, 1:], (1, 0), (0, 1))
        rising = (labels[1:, :-1], labels[:-1, 1:], (0, 0), (1, 1))
        for one, other, *between in (falling, rising):
            gaps = np.argwhere((one > 0) & (other > 0) & (one != other))
            if len(gaps):
                x, y = (int(v) for v in gaps[0])
                spots = [(x + dx, y + dy) for dx, dy in between]
                wall = next((p for p in spots if tiles[p] == TileType.WALL), spots[0])
                tiles[wall] = TileType.FLOOR
                return True
        return False
