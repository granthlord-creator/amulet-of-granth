"""
Classes or Structs:
    HealthComponent: Current health and base maximum health of an entity.

Purpose:
    This module stores how much damage an entity can still take.
    Monsters use their base maximum directly, while the player's maximum comes from stats and gear.
    Separating health from the rest keeps damage code small.

Description:
    HealthComponent is a mutable slotted dataclass with hp and base_max_hp.
    The StatsSystem computes the true maximum for the player from class, level and gear.
    Damage and healing are applied by systems, never by the component itself.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class HealthComponent:
    hp: int
    base_max_hp: int
    leech: int = 0
    gate: int = 0
