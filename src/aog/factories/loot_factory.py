"""
Classes or Structs:
    LootFactory: Rolls random gear and consumables suited to a floor's depth.

Purpose:
    This module decides which item keys appear as loot.
    Deeper floors offer better materials, and rarer gear has a lower weight.
    Floor generation and monster drops share the same rolls, and SpellTomeTable adds the spells.

Description:
    LootFactory is a Factory over the item templates in the ContentRegistry.
    Forged gear takes its material from the floor's odds, and GearRanker may lift it above plain.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry
from aog.core.item_key import ItemKey
from aog.factories.gear_ranker import GearRanker
from aog.factories.spell_tome_table import SpellTomeTable
from aog.factories.trinket_roller import TrinketRoller

CHAMPION_PLUS_TWO = 6
FORGED_CHANCE = 0.65
CONSUMABLE_CHANCE = 0.8
TRINKET_SHARE = 0.7
CHAMPION_TRINKET_SHARE = 0.95
NEVER_ENCHANTED = ("ring", "amulet")


class LootFactory:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._tomes = SpellTomeTable(content)
        self._trinkets = TrinketRoller(content.trinkets.catalog)
        self._ranker = GearRanker(content, self._trinkets)

    def random_gear(self, floor: int, rng: random.Random) -> str:
        """Forged gear in one of the floor's materials, or a trinket or ammunition."""
        if rng.random() >= FORGED_CHANCE:
            return self._unforged(floor, rng, ammo=True)
        key = self._ranker.roll(self.forged(floor, rng), self._branch(floor), rng)
        if self._outdated(key, floor):
            key = self._ranker.roll(self.forged(floor, rng), self._branch(floor), rng)
        return key

    def champion_gear(self, floor: int, rng: random.Random) -> str:
        """Never plain: ranked gear, a trinket, or a loose item with an enchantment."""
        if rng.random() < FORGED_CHANCE:
            return self._ranker.champion(self.forged(floor, rng), self._branch(floor), rng)
        key = self._unforged(floor, rng, ammo=False)
        if self._content.item(key).kind in NEVER_ENCHANTED:
            return key
        return ItemKey(key).with_plus(2 if floor >= CHAMPION_PLUS_TWO else 1).text

    def with_trait(self, floor: int, trait: str, rng: random.Random) -> str:
        """An Awakened piece with exactly this trait, in a material that suits the floor."""
        tier, branch = self.tier(floor, rng), self._branch(floor)
        if trait in self._content.trinkets.catalog.traits:
            return self._trinkets.with_trait(trait, tier, rng, branch)
        ranks, gear = self._content.ranks.catalog, self._content.gear
        wanted = ranks.traits[trait]
        bases = [
            base
            for base in gear.bases
            if wanted in ranks.traits_of(self._content.item(gear.keys[base.key, tier][0]))
        ]
        base = rng.choices(bases, [b.weight for b in bases])[0]
        item = self._content.item(rng.choice(gear.keys[base.key, tier]))
        return self._ranker.awakened(item, trait, rng, branch)

    def forged(self, floor: int, rng: random.Random) -> str:
        catalog = self._content.gear
        base = rng.choices(catalog.bases, [b.weight for b in catalog.bases])[0]
        return rng.choice(catalog.keys[base.key, self.tier(floor, rng)])

    def tier(self, floor: int, rng: random.Random) -> int:
        """Usually what suits the floor, and almost never something far better."""
        odds = self._content.floors[floor - 1].gear_tiers
        return rng.choices(range(1, len(odds) + 1), odds)[0]

    def _outdated(self, key: str, floor: int) -> bool:
        """A plain piece worse than what the floor usually holds."""
        item, odds = self._content.item(key), self._content.floors[floor - 1].gear_tiers
        plain = not item.rank and not ItemKey.parse(key).element
        return plain and item.tier <= odds.index(max(odds))

    def _unforged(self, floor: int, rng: random.Random, ammo: bool) -> str:
        """A ring, amulet, cape or belt, or something from the list of loose items."""
        share = TRINKET_SHARE if ammo else CHAMPION_TRINKET_SHARE
        listed = rng.random() >= share
        if listed and (loose := self._loose(floor, rng, ammo)):
            return loose
        roll = self._trinkets.roll if ammo else self._trinkets.champion
        return roll(self._branch(floor), self.tier(floor, rng), rng)

    def _loose(self, floor: int, rng: random.Random, ammo: bool) -> str:
        """A listed item without a material, or an empty text when the floor has none."""
        pool = [
            it
            for it in self._content.items.values()
            if it.weight and not (it.tier or it.unique or it.consumable)
            and it.min_floor <= floor
            and (ammo or not it.is_ammo)
        ]
        if not pool:
            return ""
        return rng.choices(pool, [it.weight * (1 + it.min_floor) for it in pool])[0].key

    def _branch(self, floor: int) -> str:
        return self._content.biome_of(floor).branch

    def random_consumable(self, floor: int, rng: random.Random) -> str | None:
        """A spell tome with the floor's own odds, else often a potion or a scroll by weight."""
        tome = self._tomes.roll(floor, rng)
        if tome is not None:
            return tome
        if rng.random() >= CONSUMABLE_CHANCE:
            return None
        items = [self._content.items[k] for k in self._content.consumable_keys]
        pool = [it for it in items if it.weight and it.min_floor <= floor and not it.teaches]
        return rng.choices(pool, [it.weight for it in pool])[0].key
