"""
Classes or Structs:
    AltarPlanner: Decides on which floor the altar of each god stands.

Purpose:
    This module spreads the altars over the first branch, so every run offers them differently.
    Which god turns up first shapes the choice that a player has to make.
    Boss floors never hold an altar, and neither do the first floors.

Description:
    AltarPlanner draws one floor for each god from a random stream of its own.
    The answer follows from the seed alone, so floors can be built in any order.
    The AltarPlacer finds the tile once the floor is finished.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.concurrency.seeded_rng import derive_rng


class AltarPlanner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def on_floor(self, seed: int, floor: int) -> tuple[str, ...]:
        """The gods whose altars stand on this floor."""
        first = self._content.first_altar_floor
        floors = [
            number
            for number in self._content.branch_floors(first)
            if number >= first and not self._content.boss_on(number)
        ]
        return tuple(
            god
            for god in self._content.gods
            if derive_rng(seed, f"altar:{god}").choice(floors) == floor
        )
