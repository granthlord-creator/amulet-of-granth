"""
Classes or Structs:
    PoisonRules: Says how strong the poison in the hero's veins may become.

Purpose:
    This module keeps poison dangerous without letting it decide a fight alone.
    Poison used to grow with every bite, so a short fight could end in certain death.
    Now only the first bites add up, and later ones just keep the poison going.

Description:
    PoisonRules is a stateless rule helper used by combat, spells and lingering harm.
    A dose is what one bite or spell brings, halved by HERO_POISON_PCT and lowered by resistance.
    The total never rises above POISON_DOSES times the newest dose, but it never drops either.
"""

from __future__ import annotations

from aog.systems.constants import HERO_POISON_PCT, POISON_DOSES


class PoisonRules:
    @staticmethod
    def dose(amount: int, resist: int) -> int:
        """What one bite does to the hero each turn, rounded up."""
        return -(-amount * HERO_POISON_PCT * (100 - resist) // 10000)

    @staticmethod
    def stack(old: int, dose: int) -> int:
        """The poison after another dose."""
        return max(old, min(old + dose, dose * POISON_DOSES))
