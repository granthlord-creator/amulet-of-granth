"""
Classes or Structs:
    WornModifiers: Reads the traits and weapon habits of everything a hero wears.

Purpose:
    This module decides which effects of worn gear count.
    Wearing the same trait twice does nothing extra, and only the better number of a habit counts.
    A second weapon adds its trait, but only the stronger weapon brings its habit.

Description:
    WornModifiers is a source for the ModifierSystem composite.
    A weapon enchanted to HONED_AT or more uses the stronger numbers of its habit.
    An Echo fights without habits, so it only gets the traits.
"""

from __future__ import annotations

from collections.abc import Mapping

from aog.content.constants import HAND_SLOTS
from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.content.modifier_keys import JEALOUS
from aog.core.item_key import ItemKey
from aog.core.trinket_key import AWAKENED
from aog.ecs.entity import Entity

HONED_AT = 3


class WornModifiers:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def of(self, entity: Entity) -> dict[str, int]:
        worn: dict[str, int] = {}
        slots = entity.equipment.slots if entity.equipment is not None else {}
        main = self.main_weapon(slots)
        for slot, key in slots.items():
            item = self._content.item(key)
            self._add(worn, item.mods)
            if not entity.is_echo and (item.kind != "weapon" or slot == main):
                self._add(worn, self.habit(item, ItemKey.parse(key).plus))
        if JEALOUS in worn and len(self.awakened(slots)) > 1:
            del worn[JEALOUS]
        return worn

    def main_weapon(self, slots: Mapping[str, str]) -> str:
        """The hand with the stronger weapon; the first one when they are equal."""
        best, strongest = "", -1
        for slot in HAND_SLOTS:
            key = slots.get(slot)
            if key is None or self._content.item(key).kind != "weapon":
                continue
            power = self._content.item(key).attack + ItemKey.parse(key).plus
            if power > strongest:
                best, strongest = slot, power
        return best

    @classmethod
    def habit(cls, item: ItemTemplate, plus: int) -> dict[str, int]:
        """The numbers of the habit with this much enchantment."""
        numbers: dict[str, int] = {}
        cls._add(numbers, item.habit)
        if plus >= HONED_AT:
            cls._add(numbers, item.honed)
        return numbers

    def awakened(self, slots: Mapping[str, str]) -> list[str]:
        """Every worn item that is Awakened; a Jealous weapon counts itself."""
        return [key for key in slots.values() if self._awakened(key)]

    def _awakened(self, key: str) -> bool:
        item = self._content.item(key)
        branded = bool(ItemKey.parse(key).element) and not item.unique
        return item.rank == AWAKENED or branded

    @staticmethod
    def _add(worn: dict[str, int], extra: Mapping[str, int]) -> None:
        """Keep the better of two bonuses and the worse of two costs."""
        for name, value in extra.items():
            old = worn.get(name)
            if old is None:
                worn[name] = value
            elif (old < 0) != (value < 0):
                worn[name] = old + value
            else:
                worn[name] = max(old, value) if value >= 0 else min(old, value)
