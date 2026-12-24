"""
Classes or Structs:
    ResistanceRules: Adds up a hero's resistance to every element.

Purpose:
    This module decides how much elemental damage a hero shrugs off.
    Traits and worn gear add together and stop at the same limit as Defense.
    Only races and perks can grant immunity, so items never make an element harmless.

Description:
    ResistanceRules is a stateless Strategy called once by StatsSystem when it derives stats.
    Traits that reach a full hundred percent on their own ignore MAX_MITIGATION.
    The result maps each element to a percentage, and weaknesses are negative.
"""

from __future__ import annotations

from collections.abc import Mapping

from aog.content.constants import RESIST_NAMES
from aog.content.modifier_keys import RESIST_BY_ELEMENT
from aog.systems.constants import IMMUNE, MAX_MITIGATION
from aog.systems.traits.modifiers import Modifiers


class ResistanceRules:
    @staticmethod
    def total(innate: int, worn: int) -> int:
        """One element's resistance from traits and from gear."""
        return IMMUNE if innate >= IMMUNE else min(MAX_MITIGATION, innate + worn)

    @classmethod
    def of(cls, mods: Modifiers, worn: Mapping[str, int]) -> dict[str, int]:
        return {
            element: cls.total(mods.get(RESIST_BY_ELEMENT[element]), worn.get(element, 0))
            for element in RESIST_NAMES
        }
