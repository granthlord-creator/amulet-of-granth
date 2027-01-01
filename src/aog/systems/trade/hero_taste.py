"""
Classes or Structs:
    HeroTaste: Tells whether the hero could really use an item.

Purpose:
    This module lets shops offer something that suits the hero.
    Random gear drops everywhere, so a shop has to be better than luck.
    It also respects what a class or race refuses to wear.

Description:
    HeroTaste compares an item with the suits of the hero's class in the ShopBook.
    Trinkets suit when they raise the main attribute or no fighting attribute at all.
    Tomes suit when the hero could learn the spell now.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.item_template import ItemTemplate
from aog.ecs.entity import Entity
from aog.systems.spells.spell_learning import SpellLearning
from aog.systems.traits.equipment_rules import EquipmentRules

FIGHTING = ("str", "dex", "int")
HELD = ("weapon", "offhand")


class HeroTaste:
    def __init__(
        self, content: ContentRegistry, gear: EquipmentRules, learning: SpellLearning
    ) -> None:
        self._content = content
        self._gear = gear
        self._learning = learning

    def suits(self, hero: Entity, key: str) -> bool:
        item = self._content.item(key)
        if item.teaches:
            return self._learning.problem(hero, item.teaches) is None
        if item.consumable or item.is_ammo:
            return True
        if self._gear.forbidden(hero, key) is not None:
            return False
        if item.base:
            return self._fits(hero, item)
        raised = [stat for stat in FIGHTING if item.stats.get(stat, 0) > 0]
        return not raised or self.main_attribute(hero) in raised

    def knows(self, hero: Entity, key: str) -> bool:
        """Whether a tome would teach the hero nothing new."""
        spell, book = self._content.item(key).teaches, hero.spellbook
        return bool(spell) and book is not None and book.knows(spell)

    def main_attribute(self, hero: Entity) -> str:
        """The fighting attribute that the hero's class starts with the most of."""
        assert hero.progression is not None
        stats = self._content.classes[hero.progression.class_key].stats
        return max(FIGHTING, key=lambda stat: stats[stat])

    def _fits(self, hero: Entity, item: ItemTemplate) -> bool:
        """Forged gear: the right weapons, or armour of the right family."""
        assert hero.progression is not None
        suit = self._content.shops.suits.get(hero.progression.class_key)
        if suit is None:
            return True
        if item.kind in HELD and not item.shield:
            return item.base in suit["weapon"]
        return item.family in suit["family"]
