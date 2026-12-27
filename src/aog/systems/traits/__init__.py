"""
Classes or Structs:
    None

Purpose:
    This package holds the race, class and perk modifier machinery.
    Every rule that depends on who the character is reads from here.
    It keeps that knowledge out of the individual combat and item systems.

Description:
    The package re-exports Modifiers, ModifierSystem, PerkSystem and the gear rules.
    ModifierSystem sums modifiers and PerkSystem rolls, offers and applies perks.
    Nothing in this package runs off the main thread.
"""

from __future__ import annotations

from aog.systems.traits.modifier_system import ModifierSystem
from aog.systems.traits.modifiers import Modifiers

__all__ = ["ModifierSystem", "Modifiers"]
