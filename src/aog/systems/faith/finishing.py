"""
Classes or Structs:
    Finishing: Knows what Gorrum can make out of a worn piece when he finishes it.

Purpose:
    This module carries the last gift of Gorrum.
    Once in a run, one worn weapon or armour piece rises one material.
    A piece without a rank of its own also gets a name that nobody has heard before.

Description:
    Finishing looks up the same base in the next material and keeps enchantment, element and
    rank.
    Plain and Magic pieces become Legendary through the GearRanker, with the dice of the world.
    The FaithComponent remembers that the gift was used, even under another god.
"""

from __future__ import annotations

import random

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED, LEGENDARY, MARK, TrinketKey
from aog.ecs.entity import Entity
from aog.factories.gear_ranker import GearRanker
from aog.factories.trinket_roller import TrinketRoller
from aog.systems.faith.fresh_gear import FreshGear
from aog.systems.traits.modifiers import Modifiers


class Finishing:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content
        self._ranker = GearRanker(content, TrinketRoller(content.trinkets.catalog))

    def wanted(self, hero: Entity, mods: Modifiers, key: str) -> bool:
        """Whether Gorrum would finish this piece now."""
        faith = hero.faith
        if faith is None or faith.finished or not mods.has(mk.FINISHED):
            return False
        return self._next(key) is not None

    def _next(self, key: str) -> ItemTemplate | None:
        """The same piece in the next material."""
        item = self._content.item(key)
        if not FreshGear.forged(item) or not item.base or item.unique:
            return None
        better = (
            other
            for other in self._content.items.values()
            if other.base == item.base and other.tier == item.tier + 1 and not other.rank
        )
        return next(better, None)

    def finish(self, key: str, rng: random.Random) -> str:
        """The key of the finished piece."""
        better, parsed = self._next(key), ItemKey.parse(key)
        assert better is not None
        ranked = MARK in parsed.base
        old = TrinketKey.parse(parsed.base) if ranked else None
        if old is not None and old.rank in (AWAKENED, LEGENDARY):
            made = TrinketKey(better.key, old.rank, better.tier, old.rolls, old.word).text
        elif parsed.element:
            made = better.key
        else:
            made = self._ranker.of_rank(better, LEGENDARY, rng)
        return ItemKey(made, parsed.plus, parsed.element, parsed.count).text
