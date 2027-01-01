"""
Classes or Structs:
    FreshGear: Knows which gear is new to the hero and how much stronger that makes it.

Purpose:
    This module carries Gorrum's passive gift and his taste for better materials.
    Gear that the hero has never worn is stronger for two floors.
    Each step to a better material pleases him only once for each place.

Description:
    FreshGear is stateless and keeps its notes in the FaithComponent.
    StatsSystem asks it for every worn piece while it adds up the hero's numbers.
    Items are told apart by their key, so a second piece of the same kind is not new.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.ecs.entity import Entity
from aog.systems.faith.constants import FRESH_FLOORS, FRESH_PCT
from aog.systems.traits.modifiers import Modifiers

JEWELRY = frozenset({"ring", "amulet", "cape", "belt"})


class FreshGear:
    @classmethod
    def forged(cls, item: ItemTemplate) -> bool:
        """Weapons and armour, which a smith cares about."""
        return bool(item.slots) and item.kind not in JEWELRY and not item.stack

    @classmethod
    def know(cls, hero: Entity, content: ContentRegistry) -> None:
        """What the hero wears when they join is nothing new."""
        assert hero.faith is not None and hero.equipment is not None
        for key in hero.equipment.slots.values():
            item = content.item(key)
            if cls.forged(item):
                hero.faith.worn.add(key)
                place = item.kind
                hero.faith.best[place] = max(item.tier, hero.faith.best.get(place, 0))

    @classmethod
    def put_on(
        cls, hero: Entity, key: str, content: ContentRegistry, longer: int = 0
    ) -> bool:
        """Note a piece that was put on; True when its material is better than ever before."""
        faith, item = hero.faith, content.item(key)
        if faith is None or not cls.forged(item):
            return False
        if key not in faith.worn:
            faith.worn.add(key)
            faith.fresh[key] = FRESH_FLOORS + longer
        better = item.tier > faith.best.get(item.kind, 0)
        faith.best[item.kind] = max(item.tier, faith.best.get(item.kind, 0))
        return better

    @staticmethod
    def new_floor(hero: Entity) -> None:
        """The shine wears off with every new floor."""
        assert hero.faith is not None
        left = {key: floors - 1 for key, floors in hero.faith.fresh.items()}
        hero.faith.fresh = {key: floors for key, floors in left.items() if floors > 0}

    @staticmethod
    def extra(hero: Entity, mods: Modifiers, key: str, value: int) -> int:
        """What a worn piece adds to this value while it is fresh off the anvil."""
        faith = hero.faith
        if faith is None or value <= 0 or key not in faith.fresh or not mods.has(mk.FRESH_ANVIL):
            return 0
        return max(1, round(value * FRESH_PCT / 100))
