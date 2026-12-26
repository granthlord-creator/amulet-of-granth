"""
Classes or Structs:
    TreasurePlanner: Decides which floor of a branch holds its guaranteed treasure.

Purpose:
    This module makes sure that every branch has exactly one Scroll of Acquirement.
    The floor changes with every run, so players keep looking for it.
    Boss and guard floors never hold it, because no loot lies there.

Description:
    TreasurePlanner is a stateless Service over the floor list of the ContentRegistry.
    It derives its own random stream from the run's seed and the branch.
    The answer never depends on the order in which floors are built.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry


class TreasurePlanner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def on_floor(self, seed: int, floor: int) -> tuple[str, ...]:
        content = self._content
        branch = content.biome_of(floor).branch
        floors = [
            number
            for number in content.branch_floors(floor)
            if not (content.floors[number - 1].boss or content.floors[number - 1].guards)
        ]
        return tuple(
            key
            for key in content.branch_loot
            if derive_rng(seed, f"treasure:{branch}:{key}").choice(floors) == floor
        )
