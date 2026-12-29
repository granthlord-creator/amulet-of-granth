"""
Classes or Structs:
    RankedSamples: Example ranked weapons, shields and armour for the debug armory.

Purpose:
    This module lets a tester hand out ranked gear although no list of it exists.
    Every trait appears on the first steel or yew item that can carry it.
    A Magic helmet and two Legendary pieces show the other ranks.

Description:
    RankedSamples is a stateless Factory on top of GearRanker.
    A fixed seed makes the examples the same each time the armory is drawn.
    Elements are left out, because the armory's scroll already gives those.
"""

from __future__ import annotations

import random

from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.core.trinket_key import LEGENDARY, MAGIC
from aog.factories.gear_ranker import GearRanker
from aog.factories.trinket_roller import TrinketRoller

SAMPLE_TIER = 3


class RankedSamples:
    @staticmethod
    def of(content: ContentRegistry) -> dict[str, ItemTemplate]:
        ranker = GearRanker(content, TrinketRoller(content.trinkets.catalog))
        catalog, rng = content.ranks.catalog, random.Random(SAMPLE_TIER)
        forged = [item for item in content.items.values() if item.tier == SAMPLE_TIER]
        keys = [
            ranker.awakened(
                next(i for i in forged if trait in catalog.traits_of(i)), trait.key, rng
            )
            for trait in catalog.traits.values()
            if not trait.element
        ]
        keys.append(ranker.of_rank(content.items["steel_helm"], MAGIC, rng))
        for key in ("steel_sword", "steel_plate"):
            keys.append(ranker.of_rank(content.items[key], LEGENDARY, rng))
        return {key: content.item(key) for key in keys}
