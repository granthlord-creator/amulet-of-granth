"""
Classes or Structs:
    PowerLooks: Finds the background colours of any ability or spell.

Purpose:
    This module colours the buttons, so powers that belong together look like a group.
    An ability wears the colour of its class and a spell wears the colour of its school.
    A spell of two schools shows both colours, so its schools are clear at a glance.

Description:
    CLASS_TINTS and SCHOOL_TINTS are lookup tables from content keys to colours.
    Powers without an entry fall back to their own colour, so new content needs no code here.
    The pictures themselves come from the PowerIconPainter of the theme.
"""

from __future__ import annotations

from aog.core.types import Color
from aog.systems.game_rules import GameRules
from aog.ui.theme.constants import GLASS_EDGE

CLASS_TINTS: dict[str, Color] = {
    "warrior": (138, 47, 42),
    "rogue": (61, 90, 58),
    "berserker": (160, 74, 24),
    "paladin": (143, 122, 53),
    "monk": (176, 112, 42),
    "ranger": (104, 122, 40),
    "alchemist": (60, 111, 106),
    "blood_warlock": (110, 16, 48),
    "elementalist": (74, 78, 160),
}
SCHOOL_TINTS: dict[str, Color] = {
    "blood": (138, 16, 48),
    "poison": (63, 122, 42),
    "earth": (125, 92, 46),
    "fire": (181, 64, 28),
    "lightning": (38, 136, 138),
    "frost": (43, 111, 176),
    "wind": (95, 138, 124),
}


class PowerLooks:
    @classmethod
    def tints(
        cls, rules: GameRules, key: str, class_key: str = "", element: str = ""
    ) -> tuple[Color, ...]:
        """One colour, or two for a spell of two schools; an ability may borrow its element's."""
        spell = rules.content.spells.get(key)
        if spell is not None:
            return tuple(SCHOOL_TINTS.get(s, spell.color) for s in spell.schools) or (spell.color,)
        ability = rules.abilities.get(key)
        if element:
            return (SCHOOL_TINTS[element],)
        if class_key in CLASS_TINTS:
            return (CLASS_TINTS[class_key],)
        return (ability.icon_color if ability is not None else GLASS_EDGE,)
