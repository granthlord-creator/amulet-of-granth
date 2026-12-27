"""
Classes or Structs:
    MutagenRules: Turns Intelligence into melee damage while a Mutagen lasts.

Purpose:
    This module lets a clever Alchemist fight with their hands for a while.
    The bonus grows with Intelligence, the stat that bombs already want.
    Arrows and bombs get nothing, because only the body has changed.

Description:
    MutagenRules is stateless and reads the mutagen buff of the hero.
    CombatSystem multiplies melee hits with it, and the plates above the health bar show it.
    The percentage is a whole number out of one hundred.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.crafts.constants import MUTAGEN, MUTAGEN_PCT_PER_INT
from aog.systems.derived_stats import DerivedStats


class MutagenRules:
    @staticmethod
    def pct(player: Entity, stats: DerivedStats) -> int:
        """Percent of extra melee damage right now."""
        if MUTAGEN not in player.status.buffs:
            return 0
        return MUTAGEN_PCT_PER_INT * stats.intelligence

    @classmethod
    def factor(cls, player: Entity, stats: DerivedStats) -> float:
        return 1 + cls.pct(player, stats) / 100
