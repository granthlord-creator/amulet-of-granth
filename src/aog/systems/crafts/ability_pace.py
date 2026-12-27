"""
Classes or Structs:
    AbilityPace: How long a class ability needs before it is ready again.

Purpose:
    This module applies the quick hands of Humans to class abilities.
    The registry, the Kunai and the texts of the interface ask the same question here.
    Spells are not abilities, so they always need their full time.

Description:
    AbilityPace is stateless and reads the QUICK_ABILITIES modifier.
    It rounds to whole turns and never goes below one.
    An ability without a recharge stays without one.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.systems.traits.modifiers import Modifiers


class AbilityPace:
    @staticmethod
    def turns(mods: Modifiers, cooldown: int) -> int:
        if cooldown <= 0:
            return 0
        return max(1, round(cooldown * (100 - mods.get(mk.QUICK_ABILITIES)) / 100))
