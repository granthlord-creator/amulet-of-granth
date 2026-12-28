"""
Classes or Structs:
    ExplorationMemory: Per-floor record of which tiles the player has ever seen.

Purpose:
    This module remembers explored tiles so the map stays drawn after you look away.
    Auto-explore and click-to-move only path through tiles you have seen.
    It is player knowledge, not world state, so rewinding never forgets it.

Description:
    ExplorationMemory keeps one boolean numpy array per floor number.
    The reveal method ORs the current field of view into the floor's array.
    Item spots that auto-explore already stopped on are remembered per floor as well.
"""

from __future__ import annotations

import numpy as np

from aog.core.types import Point


class ExplorationMemory:
    """Explored tiles and visited item spots, per floor."""

    def __init__(self) -> None:
        self._explored: dict[int, np.ndarray] = {}
        self._seen_items: dict[int, set[Point]] = {}

    def explored(self, floor: int, shape: tuple[int, int]) -> np.ndarray:
        if floor not in self._explored:
            self._explored[floor] = np.zeros(shape, dtype=bool)
        return self._explored[floor]

    @property
    def floors(self) -> tuple[int, ...]:
        """Every floor the player has seen a part of."""
        return tuple(sorted(self._explored))

    def tiles(self, floor: int) -> np.ndarray:
        return self._explored[floor]

    def reveal(self, floor: int, visible: np.ndarray) -> None:
        self.explored(floor, visible.shape)[:] |= visible

    def seen_items(self, floor: int) -> set[Point]:
        return self._seen_items.setdefault(floor, set())
