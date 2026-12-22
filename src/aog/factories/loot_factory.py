"""
Classes or Structs:
    LootFactory: Rolls random gear and consumables suited to a floor's depth.

Purpose:
    This module decides which item keys appear as loot.
    Deeper floors unlock better gear, and rarer gear has a lower weight.
    Floor generation and monster drops share the same rolls.

Description:
    LootFactory is a Factory over the item templates in the ContentRegistry.
    Gear weight grows with its minimum floor, so deep finds stay exciting on deep floors.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry


class LootFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def random_gear(self, floor: int, rng: random.Random) -> str:
        pool = [
            it
            for it in self._content.items.values()
            if not (it.unique or it.starter or it.consumable) and it.min_floor <= floor
        ]
        weights = [it.weight * (1 + it.min_floor) for it in pool]
        return rng.choices(pool, weights)[0].key

    def random_consumable(self, floor: int, rng: random.Random) -> str:
        pool = [
            self._content.items[k]
            for k in self._content.consumable_keys
            if self._content.items[k].min_floor <= floor
        ]
        return rng.choices(pool, [it.weight for it in pool])[0].key
