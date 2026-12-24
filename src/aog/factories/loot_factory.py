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
from aog.core.item_key import ItemKey

CHAMPION_PLUS_TWO = 6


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

    def champion_gear(self, floor: int, rng: random.Random) -> str:
        """Better gear: enchanted, or a plain weapon with an element."""
        items = self._content.items
        pool = [
            it
            for it in items.values()
            if it.min_floor <= floor
            and not (it.unique or it.starter or it.consumable or it.is_ammo)
        ]
        item = rng.choices(pool, [it.weight * (1 + it.min_floor) for it in pool])[0]
        if item.kind == "weapon" and not (item.element or item.launcher) and rng.random() < 0.5:
            element = rng.choice(sorted(self._content.elements))
            return ItemKey(item.key).with_element(element).text
        return ItemKey(item.key).with_plus(2 if floor >= CHAMPION_PLUS_TWO else 1).text

    def random_consumable(self, floor: int, rng: random.Random) -> str:
        pool = [
            self._content.items[k]
            for k in self._content.consumable_keys
            if self._content.items[k].min_floor <= floor
        ]
        return rng.choices(pool, [it.weight for it in pool])[0].key
