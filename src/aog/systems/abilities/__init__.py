"""
Classes or Structs:
    None

Purpose:
    This package holds the player's active abilities on the hotbar.
    Cleave hits every neighbour and Second Wind heals a share of maximum health.
    Each ability is a Strategy with its own name and cooldown.

Description:
    All abilities derive from BaseAbility and are collected by AbilityRegistry.
    UseAbilityCommand looks an ability up by name and starts its cooldown.
    Cooldowns tick down in the StatusSystem once per turn.
"""

from __future__ import annotations

from aog.systems.abilities.ability_registry import AbilityRegistry
from aog.systems.abilities.base_ability import BaseAbility

__all__ = ["AbilityRegistry", "BaseAbility"]
