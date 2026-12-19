"""
Classes or Structs:
    ManaComponent: The player's current and maximum mana and progress toward the next point.

Purpose:
    This module stores the player's mana, the resource most spells cost.
    A fresh component holds zero of zero, which the mana rules read as a full pool.
    When Intelligence or level raise the maximum, current mana rises by the same amount.

Description:
    ManaComponent is a mutable slotted dataclass with current, maximum and regeneration progress.
    ManaSystem keeps maximum in step with StatsSystem.max_mana whenever the rules touch mana.
    All values are plain integers, so rewinds, peeks and fingerprints copy them exactly.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class ManaComponent:
    current: int = 0
    maximum: int = 0
    progress: int = 0
