"""
Classes or Structs:
    GiftRoller: Rolls the three Awakened items that a Scroll of Acquirement offers.

Purpose:
    This module turns one rare scroll into a real choice.
    There is always a weapon, a piece of armour or a shield, and a trinket.
    Nobody is offered something that their race or class refuses to wear.

Description:
    GiftRoller is a Factory on top of LootFactory, GearRanker and TrinketRoller.
    Materials follow the usual odds of the floor, including the tiny chance of a better one.
    The caller passes the random stream and a test for what the hero may wear.
"""

from __future__ import annotations

import random
from collections.abc import Callable

from aog.content.content_registry import ContentRegistry
from aog.content.gear_rank_catalog import ARMOUR, WEAPON, GearRankCatalog
from aog.core.trinket_key import AWAKENED
from aog.factories.gear_ranker import GearRanker
from aog.factories.loot_factory import LootFactory
from aog.factories.trinket_roller import TrinketRoller


class GiftRoller:
    def __init__(self, content: ContentRegistry, loot: LootFactory) -> None:
        self._content = content
        self._loot = loot
        self._kinds = tuple(content.trinkets.catalog.kinds.values())
        self._trinkets = TrinketRoller(content.trinkets.catalog)
        self._ranker = GearRanker(content, self._trinkets)

    def roll(
        self, floor: int, rng: random.Random, wearable: Callable[[str], bool]
    ) -> tuple[str, ...]:
        gear = tuple(self._gear(side, floor, rng, wearable) for side in (WEAPON, ARMOUR))
        kind = rng.choices(self._kinds, [k.weight for k in self._kinds])[0]
        trinket = self._trinkets.of_rank(kind, AWAKENED, self._loot.tier(floor, rng), rng)
        return *gear, trinket.text

    def _gear(
        self, side: str, floor: int, rng: random.Random, wearable: Callable[[str], bool]
    ) -> str:
        while True:
            key = self._loot.forged(floor, rng)
            item = self._content.item(key)
            orb = item.kind == "offhand" and GearRankCatalog.is_magic(item)
            if GearRankCatalog.side(item) == side and not orb and wearable(key):
                return self._ranker.of_rank(item, AWAKENED, rng)
