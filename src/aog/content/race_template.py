"""
Classes or Structs:
    RaceTemplate: Frozen description of a playable race such as Dwarf or Vampire.

Purpose:
    This module describes what a race adds to any class the player picks.
    The character screen, the player factory and every rule that reads modifiers use it.
    Adding a race only needs a new entry in races json.

Description:
    RaceTemplate is a frozen slotted dataclass loaded from JSON by CharacterContentLoader.
    It holds stat adjustments, a modifier table, a racial ability key and a skin colour.
    The pros and cons lines are shown on the character screen so players see the trade-off.
"""

from __future__ import annotations

from dataclasses import dataclass

from aog.core.types import Color


@dataclass(frozen=True, slots=True)
class RaceTemplate:
    key: str
    name: str
    blurb: str
    stats: dict[str, int]
    mods: dict[str, int]
    ability: str
    skin: Color
    pros: tuple[str, ...]
    cons: tuple[str, ...]
