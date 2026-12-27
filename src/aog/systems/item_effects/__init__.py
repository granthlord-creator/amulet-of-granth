"""
Classes or Structs:
    None

Purpose:
    This package holds what each scroll and potion actually does.
    Every consumable kind is its own small Strategy class.
    Adding a new scroll means adding one class and one registry line.

Description:
    All effects derive from BaseItemEffect and are built by ItemEffectRegistry.
    Effects receive the systems they need through their constructors.
    ItemUseSystem validates targets, consumes the item and then calls the effect.
"""

from __future__ import annotations

from aog.systems.item_effects.base_item_effect import BaseItemEffect
from aog.systems.item_effects.item_effect_registry import ItemEffectRegistry

__all__ = ["BaseItemEffect", "ItemEffectRegistry"]
