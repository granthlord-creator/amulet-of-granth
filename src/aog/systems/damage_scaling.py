"""
Classes or Structs:
    DamageScaling: Turns attributes into percentage increases of gear and ability damage.

Purpose:
    This module keeps one rule for the whole game, that damage comes from gear and abilities.
    Strength, Dexterity and Intelligence only make that damage grow by a share.
    A weak weapon therefore stays weak in anyone's hands until better gear is found.

Description:
    DamageScaling is a stateless set of pure formulas used by the stats, shot and spell rules.
    Strength also adds a tiny flat amount, set by STR_FLAT_DIVISOR so it is easy to remove.
    The stat breakdown calls the same formulas, so the character sheet can never disagree.
"""

from __future__ import annotations

from aog.systems.constants import (
    ABILITY_PCT_PER_INT,
    ABILITY_PCT_PER_LEVEL,
    DEX_SHOT_PCT,
    STR_DAMAGE_PCT,
    STR_FLAT_DIVISOR,
)

DEFAULT_SHOT_PCT = 3


class DamageScaling:
    @staticmethod
    def melee(weapon: int, strength: int) -> int:
        """Weapon damage raised by Strength."""
        flat = strength // STR_FLAT_DIVISOR
        return (weapon + flat) * (100 + STR_DAMAGE_PCT * strength) // 100

    @staticmethod
    def shot(power: int, dexterity: int, launcher: str) -> int:
        """Launcher and ammunition damage raised by Dexterity."""
        pct = DEX_SHOT_PCT.get(launcher, DEFAULT_SHOT_PCT)
        return power * (100 + pct * dexterity) // 100

    @staticmethod
    def ability_pct(intelligence: int, level: int, bonus: int = 0) -> int:
        """Spell and ability damage as a percentage of its base power."""
        learned = ABILITY_PCT_PER_INT * intelligence + ABILITY_PCT_PER_LEVEL * (level - 1)
        return 100 + learned + bonus
