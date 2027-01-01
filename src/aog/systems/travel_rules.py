"""
Classes or Structs:
    TravelRules: Tells why the hero can't set out for another floor right now.

Purpose:
    This module keeps travel from becoming an escape.
    A trip may only begin when nobody is after the hero and nothing is hurting them.
    The window and the trip itself ask the same question, so they always agree.

Description:
    TravelRules is a stateless helper that only reads the world.
    Enemies that have not noticed the hero don't forbid a trip, just like any other walk.
    It never mentions enemies that are out of sight, because that would give them away.
"""

from __future__ import annotations

from aog.ecs.world import World
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.foe_watch import FoeWatch
from aog.systems.rest_system import RestSystem


class TravelRules:
    @staticmethod
    def refusal(world: World) -> str | None:
        if BossRules.fighting(world):
            return "Can't travel in a boss fight"
        if FoeWatch.after(world):
            return "Can't travel with an enemy after you"
        if RestSystem.suffers(world.player):
            return "Can't travel while poisoned, bleeding or burning"
        return None
