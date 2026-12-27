"""
Classes or Structs:
    BuffBonus: Frozen set of flat stat changes that a timed buff grants while it lasts.

Purpose:
    This module lets spell buffs change stats without a special case for each buff.
    Earth wards, blood pacts and molten shells all add defense, thorns, damage or attributes.
    The stats system adds up every active bonus in one loop.

Description:
    BuffBonus is a frozen slotted dataclass of attribute bonuses and flat derived-stat bonuses.
    The BUFF_BONUSES table in systems constants maps buff keys to these values.
    StatsSystem reads it while deriving the player's stats, so bonuses vanish when the buff ends.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class BuffBonus:
    stats: dict[str, int] = field(default_factory=dict)
    defense: int = 0
    thorns: int = 0
    lifesteal: int = 0
    regen: int = 0
    damage_pct: int = 0
    spell_power: int = 0
