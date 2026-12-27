"""
Classes or Structs:
    CraftClock: Moves the small counters of class powers one turn forward.

Purpose:
    This module lets thrown Kunai come back and old blood debts fade.
    Both happen by themselves, and a Berserker's old wounds are written down on the way.
    It keeps class rules out of the general StatusSystem.

Description:
    StatusSystem calls tick once a turn for the hero.
    The counters live in the CraftComponent, so rewinding restores them.
    Races that act faster also get their Kunai back sooner, through AbilityPace.
"""

from __future__ import annotations

from aog.components.craft_component import KUNAI_HELD
from aog.ecs.entity import Entity
from aog.systems.crafts.ability_pace import AbilityPace
from aog.systems.crafts.blood_debt import BloodDebt
from aog.systems.crafts.constants import KUNAI_EVERY
from aog.systems.crafts.fury import FuryRules
from aog.systems.crafts.rampage import RampageRules
from aog.systems.traits.modifiers import Modifiers


class CraftClock:
    @staticmethod
    def tick(player: Entity, mods: Modifiers) -> None:
        craft = player.craft
        if craft is None:
            return
        BloodDebt.tick(player)
        RampageRules.settle(player)
        FuryRules.remember(player, mods)
        if craft.kunai >= KUNAI_HELD:
            craft.kunai_wait = 0
            return
        craft.kunai_wait -= 1
        if craft.kunai_wait <= 0:
            craft.kunai += 1
            craft.kunai_wait = AbilityPace.turns(mods, KUNAI_EVERY)
