"""
Classes or Structs:
    None

Purpose:
    This package holds the small effect steps that every data-driven spell is built from.
    Damage, lingering harm, conditions, chains, displacement, healing, buffs and zones live here.
    Combining these steps in spells json creates the seven schools and their duo spells.

Description:
    BaseSpellEffect is the Strategy interface and SpellEffectRegistry maps step types to it.
    Each step reads its numbers from a SpellEffectSpec and shares a SpellContext with the others.
    Everything runs on the main thread inside a command's resolution.
"""

from __future__ import annotations

from aog.systems.spells.effects.base_spell_effect import BaseSpellEffect
from aog.systems.spells.effects.spell_effect_registry import SpellEffectRegistry

__all__ = ["BaseSpellEffect", "SpellEffectRegistry"]
