"""
Classes or Structs:
    ProgressionComponent: The player's class, experience level and base attributes.

Purpose:
    This module stores everything about how the player has grown.
    Level-ups raise attributes, and potions of Fortitude raise Vitality for good.
    Gear bonuses are not stored here, they are added by the StatsSystem.

Description:
    ProgressionComponent is a mutable slotted dataclass with class key, level, xp and stats.
    Stats is a dictionary from attribute key to its base value.
    ExperienceSystem raises the level and the class's next attribute in its cycle.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class ProgressionComponent:
    class_key: str
    level: int = 1
    xp: int = 0
    stats: dict[str, int] = field(default_factory=dict)
