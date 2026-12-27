"""
Classes or Structs:
    DefenseRules: The one formula that turns Defense into damage blocked.

Purpose:
    This module decides how much of a physical hit Defense stops.
    Heroes and monsters share the formula, so armour means the same on both sides.
    Armour always helps a little more, but it can never cancel a whole hit.

Description:
    DefenseRules is a stateless Strategy used by melee, arrows, echoes and the interface.
    Blocked share is Defense divided by Defense plus DEFENSE_HALF, up to MAX_MITIGATION percent.
    Defense below zero raises the damage by the mirrored share, so Rage keeps its price.
"""

from __future__ import annotations

from aog.systems.constants import DEFENSE_HALF, MAX_MITIGATION


class DefenseRules:
    @staticmethod
    def blocked(defense: int) -> float:
        """Percent of physical damage stopped; negative when Defense is below zero."""
        share = 100 * defense / (abs(defense) + DEFENSE_HALF)
        return min(MAX_MITIGATION, share)

    @classmethod
    def summary(cls, defense: int) -> str:
        """The effect in words, for the character sheet."""
        blocked = round(cls.blocked(defense))
        return f"{abs(blocked)}% {'less' if blocked >= 0 else 'more'} physical damage"

    @classmethod
    def left(cls, amount: float, defense: int) -> float:
        """Physical damage left before rounding, so mixed hits are rounded only once."""
        return amount * (100 - cls.blocked(defense)) / 100

    @classmethod
    def hit(cls, amount: int, defense: int) -> int:
        """Whole damage of a purely physical hit, at least one."""
        return max(1, round(cls.left(amount, defense)))
