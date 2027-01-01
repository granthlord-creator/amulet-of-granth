"""
Classes or Structs:
    ShopPlanner: Decides which shop stands on which floor.

Purpose:
    This module spreads a few shops over every branch.
    A run rarely has all kinds, so finding the right shop stays a matter of luck.
    Boss floors and the first floors never have one, and no kind comes twice in a branch.

Description:
    ShopPlanner draws the whole plan of a branch from one random stream of its own.
    The answer follows from the seed alone, so floors can be made in any order.
    The ShopPlacer finds the niche once the floor is finished.
"""

from __future__ import annotations

from aog.concurrency.seeded_rng import derive_rng
from aog.content.content_registry import ContentRegistry


class ShopPlanner:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def on_floor(self, seed: int, floor: int) -> str:
        """The kind of the shop on this floor, or an empty text."""
        return self.plan(seed, floor).get(floor, "")

    def plan(self, seed: int, floor: int) -> dict[int, str]:
        """Every shop of the branch that this floor belongs to."""
        content, book = self._content, self._content.shops
        branch = content.biome_of(floor).branch
        floors = [
            number
            for number in content.branch_floors(floor)
            if number >= book.first_floor and not content.boss_on(number)
        ]
        rng = derive_rng(seed, f"shops:{branch}")
        count = min(len(floors), rng.choice(book.counts.get(branch, (0,))))
        weights = {key: kind.weight for key, kind in book.kinds.items()}
        kinds: list[str] = []
        for _ in range(count):
            kinds.append(rng.choices(list(weights), list(weights.values()))[0])
            del weights[kinds[-1]]
        return dict(zip(rng.sample(floors, count), kinds))
