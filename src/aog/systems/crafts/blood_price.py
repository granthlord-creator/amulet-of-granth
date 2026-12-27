"""
Classes or Structs:
    BloodPrice: Makes spells stronger the more blood the hero owes.

Purpose:
    This module rewards a Blood Warlock who keeps spending health.
    The bonus is gone once the debt is paid back or forgotten.
    The price of a spell already counts for that same spell.

Description:
    BloodPrice is stateless and compares the debt with maximum health.
    SpellHarm multiplies the hits of spells with it, but abilities get nothing.
    The plates above the health bar show the same number.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.ecs.entity import Entity
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.crafts.constants import BLOOD_PRICE_CAP_PCT, BLOOD_PRICE_PER_PCT
from aog.systems.stats_system import StatsSystem


class BloodPrice:
    @staticmethod
    def pct(player: Entity, stats: StatsSystem) -> int:
        """Percent of extra spell damage right now."""
        owed = BloodDebt.owed(player)
        if not owed or not stats.modifiers.of(player).has(mk.BLOOD_PRICE):
            return 0
        bonus = owed * 100 * BLOOD_PRICE_PER_PCT // stats.max_hp(player)
        return min(BLOOD_PRICE_CAP_PCT, bonus)

    @classmethod
    def raised(cls, player: Entity, stats: StatsSystem, amount: int) -> int:
        """The damage of a spell after the bonus."""
        return amount * (100 + cls.pct(player, stats)) // 100
