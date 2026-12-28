"""
Classes or Structs:
    FoeStrength: Works out how much of its strength an enemy has left.

Purpose:
    This module is the one place for everything that makes an enemy hurt the hero less.
    A struck pressure point and a broken stance both weaken blows, arrows and spells.
    They multiply, so an enemy that suffers from both is very weak.

Description:
    FoeStrength is stateless and reads the conditions of the attacker.
    CombatSystem asks it for blows, and AfflictionSystem for everything else.
    The hero and an Echo always keep their full strength.
"""

from __future__ import annotations

from aog.ecs.entity import Entity
from aog.systems.constants import GRIEF_BLOW_PCT
from aog.systems.crafts.constants import (
    NUMBED,
    NUMBED_BLOW_PCT,
    PRESSURE_BLOW_PCT,
    PRESSURED,
)
from aog.systems.echo.constants import DEAD_MAN, DEAD_MAN_BLOW_PCT


class FoeStrength:
    @staticmethod
    def soften(attacker: Entity, amount: int) -> int:
        """The damage that is left of an enemy's blow, arrow or spell."""
        if attacker.is_player or amount <= 0:
            return amount
        buffs = attacker.status.buffs
        if PRESSURED in buffs:
            amount = amount * PRESSURE_BLOW_PCT // 100
        if NUMBED in buffs:
            amount = amount * NUMBED_BLOW_PCT // 100
        if DEAD_MAN in buffs:
            amount = amount * DEAD_MAN_BLOW_PCT // 100
        if "mourned" in buffs:
            amount = amount * GRIEF_BLOW_PCT // 100
        return max(1, amount)
