"""
Classes or Structs:
    SpellRequirements: Checks the gear a spell needs, such as a bow for Fire Arrow.

Purpose:
    This module keeps equipment requirements of spells in one place.
    Fire Arrow is shot from a bow, so it cannot be cast with a sword or a crossbow in hand.
    Monsters carry their weapons in their stat block, so only players are checked.

Description:
    SpellRequirements reads the main-hand item template through the ContentRegistry.
    A bow is any item whose style or kind mentions bow but not crossbow.
    The unmet method returns a short reason for the hotbar and the targeting overlay.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.content.spell_template import SpellTemplate
from aog.ecs.entity import Entity
from aog.systems.spells.constants import BOW_WORD, CROSSBOW_WORD

MAIN_HAND = "hand1"


class SpellRequirements:
    def __init__(self, content: ContentRegistry) -> None:
        self._content = content

    def has_bow(self, caster: Entity) -> bool:
        if caster.equipment is None:
            return False
        key = caster.equipment.slots.get(MAIN_HAND)
        if key is None:
            return False
        item = self._content.item(key)
        words = f"{item.style} {item.kind}".lower()
        return BOW_WORD in words.replace(CROSSBOW_WORD, "")

    def unmet(self, caster: Entity, template: SpellTemplate) -> str | None:
        if not caster.is_player or not template.requires:
            return None
        if template.requires == BOW_WORD and not self.has_bow(caster):
            return "Needs a bow"
        return None
