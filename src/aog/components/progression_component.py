"""
Classes or Structs:
    ProgressionComponent: The player's race, class, experience level, base attributes and perks.

Purpose:
    This module stores everything about how the player has grown.
    Level-ups raise attributes, perks add bonuses, and potions of Fortitude raise Vitality for good.
    Gear bonuses are not stored here, they are added by the StatsSystem.

Description:
    ProgressionComponent is a mutable slotted dataclass with race, class, level, xp and stats.
    Stats is a dictionary from attribute key to its base value, and perks lists perk keys in order.
    LevelUpSystem fills level_ups, PerkSystem fills perks and TalentSystem fills talents.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from aog.content.character_choice import DEFAULT_RACE


@dataclass(slots=True)
class ProgressionComponent:
    class_key: str
    level: int = 1
    xp: int = 0
    stats: dict[str, int] = field(default_factory=dict)
    race_key: str = DEFAULT_RACE
    perks: list[str] = field(default_factory=list)
    talents: list[str] = field(default_factory=list)
    level_ups: dict[str, int] = field(default_factory=dict)
