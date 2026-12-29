"""
Classes or Structs:
    TrinketSamples: Example rings, amulets, capes and belts for the debug armory.

Purpose:
    This module lets a tester hand out small gear although no list of it exists.
    Every material, trait and resistance appears once for each kind that can have it.
    One Legendary per kind shows what the best finds look like.

Description:
    TrinketSamples is a stateless Factory on top of TrinketRoller.
    A fixed seed makes the examples the same each time the armory is drawn.
    The samples never reach the loot of a real run.
"""

from __future__ import annotations

import random

from aog.content.constants import RESIST_NAMES
from aog.content.item_template import ItemTemplate
from aog.content.trinket_forge import TrinketForge
from aog.core.trinket_key import AWAKENED, LEGENDARY, MAGIC, PLAIN, TrinketKey
from aog.factories.trinket_roller import TrinketRoller

SAMPLE_TIER = 3


class TrinketSamples:
    @staticmethod
    def of(forge: TrinketForge) -> dict[str, ItemTemplate]:
        catalog, rng = forge.catalog, random.Random(SAMPLE_TIER)
        roller, keys = TrinketRoller(catalog), []
        for kind in catalog.kinds.values():
            size = catalog.resistance[SAMPLE_TIER - 1]
            made = [f"{m.key}_{kind.kind}" for m in catalog.materials_of(kind.kind)]
            keys += [TrinketKey(name, PLAIN, SAMPLE_TIER) for name in made]
            for element in RESIST_NAMES:
                stat = roller.stat(kind, SAMPLE_TIER, rng)
                rolls = ((element, size), stat)
                keys.append(TrinketKey(rng.choice(made), MAGIC, SAMPLE_TIER, rolls))
            for trait in catalog.traits_of(kind.kind):
                rolls = roller.awakened_rolls(kind.stats, SAMPLE_TIER, rng)
                name = rng.choice(made)
                keys.append(TrinketKey(name, AWAKENED, SAMPLE_TIER, rolls, trait.key))
            keys.append(roller.of_rank(kind, LEGENDARY, SAMPLE_TIER, rng))
        return {key.text: forge.template(key.text) for key in keys}
