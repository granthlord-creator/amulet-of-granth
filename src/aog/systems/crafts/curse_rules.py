"""
Classes or Structs:
    CurseRules: Blood curses that let several enemies share their pain.

Purpose:
    This module holds the curse that defines the Blood Warlock.
    Cursed enemies bleed, and what the hero does to one also hurts the others.
    Shared pain never spreads again, so one blow can't run through the group forever.

Description:
    CurseRules reads and writes the curse as damage over time on each monster.
    CombatSystem calls share after every hit of the hero, before the struck monster dies.
    The third number of the curse is the health its victim repays, which BloodDebt reads.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.crafts.constants import BLOOD_CURSE, CURSE_SHARE_PCT, CURSE_TURNS
from aog.systems.death_system import DeathSystem


class CurseRules:
    def __init__(self, death: DeathSystem) -> None:
        self._death = death

    @staticmethod
    def is_cursed(target: Entity) -> bool:
        return BLOOD_CURSE in target.status.dots

    @classmethod
    def cursed(cls, world: World) -> list[Entity]:
        return sorted((m for m in world.monsters() if cls.is_cursed(m)), key=lambda m: m.eid)

    @staticmethod
    def lay(target: Entity, power: int, repays: int, events: list[BaseEvent]) -> None:
        target.status.dots[BLOOD_CURSE] = [power, CURSE_TURNS, repays]
        events.append(StatusAppliedEvent(target.eid, BLOOD_CURSE, CURSE_TURNS))

    def share(self, world: World, target: Entity, dealt: int, events: list[BaseEvent]) -> None:
        """Pass part of the damage dealt to one cursed enemy on to all the others."""
        passed = dealt * CURSE_SHARE_PCT // 100
        if passed <= 0 or not self.is_cursed(target):
            return
        for other in self.cursed(world):
            if other is target or not other.alive:
                continue
            other.health.hp -= passed
            events.append(DamageTickedEvent(other.eid, passed, "blood"))
            if other.health.hp <= 0:
                self._death.kill(world, other, events)
