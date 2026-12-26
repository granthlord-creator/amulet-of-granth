"""
Classes or Structs:
    PoisonRules: Says how strong poison may become, and who shrugs it off.

Purpose:
    This module keeps poison dangerous without letting it decide a fight alone.
    Poison used to grow with every bite, so a short fight could end in certain death.
    Now only the first bites add up on the hero, and bones or slime feel little of any poison.

Description:
    PoisonRules is a stateless rule helper used by combat, spells and lingering harm.
    The hero's dose is halved and resisted once, and never adds up beyond POISON_DOSES doses.
    A monster resists each tick instead, so every source of poison is covered in one place.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.constants import HERO_POISON_PCT, POISON_DOSES
from aog.systems.crafts.constants import BLADE_POISON

POISONS = frozenset({"poison", "poison_dot", "venom", BLADE_POISON})


class PoisonRules:
    @staticmethod
    def dose(amount: int, resist: int) -> int:
        """What one bite does to the hero each turn, rounded up."""
        return -(-amount * HERO_POISON_PCT * (100 - resist) // 10000)

    @staticmethod
    def stack(old: int, dose: int) -> int:
        """The poison after another dose."""
        return max(old, min(old + dose, dose * POISON_DOSES))

    @staticmethod
    def felt(target: Entity, kind: str, power: int) -> int:
        """What a tick of harm really does to a creature; the hero resisted it already."""
        if target.monster is None or kind not in POISONS:
            return power
        keen = kind == BLADE_POISON and target.status.keen_venom
        resist = target.monster.poison_resist * (1 if keen else 2)
        return -(-power * (200 - resist) // 200)
