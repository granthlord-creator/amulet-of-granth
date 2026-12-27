"""
Classes or Structs:
    TraitPicker: Chooses which trait an Awakened item wakes up with.

Purpose:
    This module makes the traits of found items fit what they sit on.
    One in four items is difficult, and another one in four weapons bends its own habit.
    The rest share common traits, some of which prefer certain weapons.

Description:
    TraitPicker is a stateless Strategy used by GearRanker and TrinketRoller.
    It first rolls the group and then a trait from it, so new traits never change the shares.
    A group without traits for the item falls back to the shared ones.
"""

from __future__ import annotations

import random
from collections.abc import Sequence

from aog.content.gear_rank_catalog import WEAPON, GearRankCatalog, GearTrait
from aog.content.item_template import ItemTemplate
from aog.content.trinket_catalog import TrinketTrait

DIFFICULT_SHARE = 0.25
OWN_SHARE = 0.25
LIKED = 2


class TraitPicker:
    @staticmethod
    def for_gear(catalog: GearRankCatalog, item: ItemTemplate, rng: random.Random) -> GearTrait:
        traits = catalog.traits_of(item)
        weapon = catalog.side(item) == WEAPON
        hard = [t for t in traits if t.difficult]
        own = [t for t in traits if weapon and not t.difficult and item.base in t.bases]
        shared = [t for t in traits if t not in hard and t not in own]
        roll = rng.random()
        if hard and roll < DIFFICULT_SHARE:
            return rng.choice(hard)
        if own and (not shared or roll < DIFFICULT_SHARE + OWN_SHARE):
            return rng.choice(own)
        weights = [LIKED if item.base in t.likes else 1 for t in shared]
        return rng.choices(shared, weights)[0]

    @staticmethod
    def for_trinket(traits: Sequence[TrinketTrait], rng: random.Random) -> TrinketTrait:
        hard = [t for t in traits if t.difficult]
        if hard and rng.random() < DIFFICULT_SHARE:
            return rng.choice(hard)
        return rng.choice([t for t in traits if not t.difficult])
