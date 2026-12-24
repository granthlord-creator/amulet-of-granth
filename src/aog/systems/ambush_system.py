"""
Classes or Structs:
    AmbushSystem: Decides when a monster in hiding strikes.

Purpose:
    This module makes Deathadders wait in hiding instead of standing in the open.
    A careful player sees the hint, keeps away or strikes first.
    A quiet hero may slip past at two tiles, but nobody steps right beside a lurker unharmed.

Description:
    AmbushSystem is asked by TimeSystem once per world turn for every lurking monster.
    At two tiles it rolls the usual notice chance from StealthSystem, and beside it is certain.
    It returns the monsters that sprang, and TimeSystem gives each of them a strike at once.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.constants import AMBUSH_RANGE
from aog.systems.stealth_system import StealthSystem


class AmbushSystem:
    def __init__(self, stealth: StealthSystem) -> None:
        self._stealth = stealth

    def spring(self, world: World, events: list[BaseEvent]) -> list[Entity]:
        """Wake every lurker that gets its chance; returns the ones that strike now."""
        if world.debug is not None and world.debug.frozen_ai:
            return []
        sprung = []
        for monster in world.monsters():
            if not monster.awareness.lurking or "frozen" in monster.status.buffs:
                continue
            distance = monster.position.distance_to(world.player.position)
            chance = self._stealth.notice_chance(world, monster) if distance <= AMBUSH_RANGE else 0
            if chance <= 0 or (distance > 1 and world.rng.random() * 100 >= chance):
                continue
            monster.awareness.notice(world.player.position.point)
            events.append(StatusAppliedEvent(monster.eid, "ambush", 1))
            world.log(f"A {monster.name} strikes from hiding!")
            sprung.append(monster)
        return sprung
