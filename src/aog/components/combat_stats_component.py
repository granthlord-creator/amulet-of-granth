"""
Classes or Structs:
    CombatStatsComponent: Base attack and defence values of an entity.

Purpose:
    This module stores the flat combat numbers of monsters.
    Monster attack and defence grow with floor depth when they are created.
    The player's numbers come from gear instead, so the player keeps these at zero.

Description:
    CombatStatsComponent is a mutable slotted dataclass with base_attack and base_defense.
    MonsterFactory fills it with template values plus depth scaling.
    CombatSystem reads it when a monster attacks or is hit.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class CombatStatsComponent:
    base_attack: int = 0
    base_defense: int = 0
