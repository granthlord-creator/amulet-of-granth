"""
Classes or Structs:
    GearRanker: Rolls whether a weapon, shield or piece of armour is more than plain.

Purpose:
    This module turns some of the forged gear into Magic, Awakened or Legendary pieces.
    Most finds stay plain, so a coloured name is always worth a look.
    Champions never leave anything plain behind.

Description:
    GearRanker is a Factory that takes a plain item key and returns the final one.
    Random stats come from TrinketRoller, so rings and helmets share their sizes.
    Every roll takes an explicit random stream, which keeps generation deterministic.
"""

from __future__ import annotations

import random
from collections.abc import Mapping

from aog.content.content_registry import ContentRegistry
from aog.content.gear_rank_catalog import WEAPON
from aog.content.item_template import ItemTemplate
from aog.content.modifier_keys import FUSSY_SCHOOLS
from aog.content.ranked_gear_forge import FUSSY, FUSSY_PCT
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, TrinketKey
from aog.factories.legend_namer import LegendNamer
from aog.factories.trait_picker import TraitPicker
from aog.factories.trinket_roller import TrinketRoller


class GearRanker:
    def __init__(self, content: ContentRegistry, trinkets: TrinketRoller) -> None:
        self._content = content
        self._catalog = content.ranks.catalog
        self._sizes = content.trinkets.catalog.resistance
        self._trinkets = trinkets

    def roll(self, key: str, branch: str, rng: random.Random) -> str:
        item = self._content.item(key)
        odds = self._odds(item, branch)
        return self.of_rank(item, rng.choices(list(odds), list(odds.values()))[0], rng, branch)

    def champion(self, key: str, branch: str, rng: random.Random) -> str:
        """Never plain, and no more often Legendary than anything else."""
        item = self._content.item(key)
        if rng.random() * 100 < self._odds(item, branch)[LEGENDARY]:
            return self.of_rank(item, LEGENDARY, rng)
        weapon = self._catalog.side(item) == WEAPON
        magic = not weapon and rng.random() * 100 < self._catalog.champion_magic
        return self.of_rank(item, MAGIC if magic else AWAKENED, rng, branch)

    def of_rank(
        self, item: ItemTemplate, rank: str, rng: random.Random, branch: str = ""
    ) -> str:
        if rank == MAGIC:
            element = self._trinkets.element(branch, rng)
            rolls = ((element, self._sizes[item.tier - 1]),)
            return TrinketKey(item.key, MAGIC, item.tier, rolls).text
        if rank == AWAKENED:
            trait = TraitPicker.for_gear(self._catalog, item, rng).key
            return self.awakened(item, trait, rng, branch)
        if rank == LEGENDARY:
            name = LegendNamer.name(rng)
            pool = self._catalog.stats_of(item)
            rolls = self._trinkets.legend_rolls(pool, item.tier, rng)
            return TrinketKey(item.key, LEGENDARY, item.tier, rolls, name).text
        return item.key

    def awakened(
        self, item: ItemTemplate, trait_key: str, rng: random.Random, branch: str = ""
    ) -> str:
        """The item with this trait and random stats; a Fussy one names its school first."""
        trait = self._catalog.traits[trait_key]
        rolls = self._trinkets.awakened_rolls(
            self._catalog.stats_of(item), item.tier, rng, branch
        )
        if trait.element:
            made = TrinketKey(item.key, AWAKENED, item.tier, rolls).text
            return ItemKey(made).with_element(trait.element).text
        if trait.key == FUSSY:
            rolls = ((rng.choice(FUSSY_SCHOOLS), FUSSY_PCT), *rolls)
        return TrinketKey(item.key, AWAKENED, item.tier, rolls, trait.key).text

    def _odds(self, item: ItemTemplate, branch: str) -> Mapping[str, float]:
        """The table of the branch; one without its own uses the last."""
        tables = self._catalog.rank_odds[self._catalog.side(item)]
        return tables.get(branch) or list(tables.values())[-1]
