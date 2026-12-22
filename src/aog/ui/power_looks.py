"""
Classes or Structs:
    PowerLook: Frozen dataclass with the icon names and the colour of one power.
    PowerLooks: Finds the look of any ability, spell or hotbar tool.

Purpose:
    This module gives every power one recognisable pixel icon.
    The hotbar, the spellbook and the character screen must show the same picture.
    A spell shows its school, and a spell of two schools shows both.

Description:
    ABILITY_ICONS and SCHOOL_ICONS are lookup tables from rule keys to shared icon shapes.
    Colours come from the abilities and spells themselves, so new content needs no code here.
    Unknown keys fall back to a spark, which keeps the interface safe with new content.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color
from aog.systems.game_rules import GameRules
from aog.systems.ranged.ranged_system import FIRE_SLOT
from aog.ui.constants import TOOL_LOOKS
from aog.ui.theme.constants import BODY, BRASS_LIGHT, LOSS

FALLBACK = "spark"
SCHOOL_ICONS: dict[str, str] = {
    "blood": "drop",
    "poison": "skull",
    "earth": "mountain",
    "fire": "flame",
    "lightning": "bolt",
    "frost": "snow",
    "wind": "wind",
}
ABILITY_ICONS: dict[str, str] = {
    "cleave": "sword",
    "second_wind": "heart",
    "shadowstep": "cloak",
    "poisoned_blade": "sword",
    "rage": "flame",
    "war_cry": "skull",
    "smite": "star",
    "lay_on_hands": "heart",
    "flurry": "fist",
    "stunning_palm": "spark",
    "bomb": "flask",
    "distill": "flask",
    "blood_bolt": "drop",
    "hex": "skull",
    "rally": "crest",
    "vanish": "cloak",
    "charge": "horns",
    "hellfire": "flame",
    "elven_grace": "boot",
    "iron_will": "shield",
    "bloodlust": "drop",
    "mist_form": "wind",
    "statue_form": "mountain",
    "borrowed_moment": "clock",
}
ABILITY_COLORS: dict[str, Color] = {"cleave": BODY, "second_wind": LOSS}


@dataclass(frozen=True, slots=True)
class PowerLook:
    icons: tuple[str, ...]
    color: Color


class PowerLooks:
    @staticmethod
    def of(rules: GameRules, key: str) -> PowerLook:
        if key in TOOL_LOOKS:
            icon, color = TOOL_LOOKS[key]
            return PowerLook((icon,), color)
        if key == FIRE_SLOT:
            return PowerLook(("bow",), BRASS_LIGHT)
        spell = rules.content.spells.get(key)
        if spell is not None:
            icons = tuple(SCHOOL_ICONS.get(school, FALLBACK) for school in spell.schools)
            return PowerLook(icons or (FALLBACK,), spell.color)
        ability = rules.abilities.get(key)
        color = ability.icon_color if ability is not None else BODY
        return PowerLook((ABILITY_ICONS.get(key, FALLBACK),), ABILITY_COLORS.get(key, color))
