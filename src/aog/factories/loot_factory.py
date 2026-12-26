"""
Classes or Structs:
    LootFactory: Rolls random gear and consumables suited to a floor's depth.

Purpose:
    This module decides which item keys appear as loot.
    Deeper floors offer better materials, and rarer gear has a lower weight.
    Floor generation and monster drops share the same rolls, and SpellTomeTable adds the spells.

Description:
    LootFactory is a Factory over the item templates in the ContentRegistry.
    Forged gear takes its material from the floor's odds, and loose items favour deep finds.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.factories.spell_tome_table import SpellTomeTable

CHAMPION_PLUS_TWO = 6
FORGED_CHANCE = 0.65
ELEMENT_CHANCE = 0.1
CHAMPION_ELEMENT_CHANCE = 0.5
NEVER_ENCHANTED = ("ring", "amulet")


class LootFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._tomes = SpellTomeTable(content)

    def random_gear(self, floor: int, rng: random.Random) -> str:
        """Forged gear in one of the floor's materials, or a trinket or ammunition."""
        if rng.random() >= FORGED_CHANCE:
            return self._loose(floor, rng, ammo=True)
        key = self.forged(floor, rng)
        if self._takes_element(key) and rng.random() < ELEMENT_CHANCE:
            return self._with_element(key, rng)
        return key

    def champion_gear(self, floor: int, rng: random.Random) -> str:
        """Better gear: enchanted, a weapon with an element, or a plain ring or amulet."""
        forged = rng.random() < FORGED_CHANCE
        key = self.forged(floor, rng) if forged else self._loose(floor, rng, ammo=False)
        if self._takes_element(key) and rng.random() < CHAMPION_ELEMENT_CHANCE:
            return self._with_element(key, rng)
        if self._content.item(key).kind in NEVER_ENCHANTED:
            return key
        return ItemKey(key).with_plus(2 if floor >= CHAMPION_PLUS_TWO else 1).text

    def forged(self, floor: int, rng: random.Random) -> str:
        catalog, odds = self._content.gear, self._content.floors[floor - 1].gear_tiers
        base = rng.choices(catalog.bases, [b.weight for b in catalog.bases])[0]
        tier = rng.choices(range(1, len(odds) + 1), odds)[0]
        return rng.choice(catalog.keys[base.key, tier])

    def _loose(self, floor: int, rng: random.Random, ammo: bool) -> str:
        """An item without a material, favouring those of deeper floors."""
        pool = [
            it
            for it in self._content.items.values()
            if not (it.tier or it.unique or it.consumable)
            and it.min_floor <= floor
            and (ammo or not it.is_ammo)
        ]
        return rng.choices(pool, [it.weight * (1 + it.min_floor) for it in pool])[0].key

    def _takes_element(self, key: str) -> bool:
        item = self._content.item(key)
        return item.kind == "weapon" and not item.launcher

    def _with_element(self, key: str, rng: random.Random) -> str:
        return ItemKey(key).with_element(rng.choice(sorted(self._content.elements))).text

    def random_consumable(self, floor: int, rng: random.Random) -> str:
        """A spell tome with the floor's own odds, else a potion or a scroll by weight."""
        tome = self._tomes.roll(floor, rng)
        if tome is not None:
            return tome
        pool = [
            self._content.items[k]
            for k in self._content.consumable_keys
            if self._content.items[k].min_floor <= floor and not self._content.items[k].teaches
        ]
        return rng.choices(pool, [it.weight for it in pool])[0].key
