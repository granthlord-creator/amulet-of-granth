"""
Classes or Structs:
    AfflictionSystem: Applies and ticks damage over time and timed conditions on any creature.

Purpose:
    This module is the one place where burning, rot, slows, freezes and roots are put on targets.
    Spells, special ammunition and monster casters all share the same rules for these effects.
    Damage over time ticks once per turn and can kill, just like poison and bleeding.

Description:
    AfflictionSystem stores damage over time in StatusComponent.dots and conditions in buffs.
    StatusSystem calls tick_dots once per TICK, and DeathSystem handles any death it causes.
    Every change appends a StatusAppliedEvent or DamageTickedEvent for the feedback Observers.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.death_system import DeathSystem

POWER = 0
TURNS = 1


class AfflictionSystem:
    def __init__(self, death: DeathSystem) -> None:
        self._death = death

    @staticmethod
    def apply_dot(
        target: Entity,
        kind: str,
        power: int,
        turns: int,
        events: list[BaseEvent],
        stack: bool = False,
    ) -> None:
        """Start or refresh a damage-over-time effect; stacking adds power, else keeps the best."""
        if not target.alive or power <= 0 or turns <= 0:
            return
        old = target.status.dots.get(kind)
        if old is None:
            target.status.dots[kind] = [power, turns]
        else:
            old[POWER] = old[POWER] + power if stack else max(old[POWER], power)
            old[TURNS] = max(old[TURNS], turns)
        events.append(StatusAppliedEvent(target.eid, kind, target.status.dots[kind][POWER]))

    @staticmethod
    def apply_condition(target: Entity, key: str, turns: int, events: list[BaseEvent]) -> None:
        """Put a timed condition such as slowed, frozen, rooted or hasted on a creature."""
        if not target.alive or turns <= 0:
            return
        buffs = target.status.buffs
        buffs[key] = max(buffs.get(key, 0), turns)
        events.append(StatusAppliedEvent(target.eid, key, turns))

    def tick_dots(self, world: World, target: Entity, events: list[BaseEvent]) -> None:
        dots = target.status.dots
        for kind in sorted(dots):
            if not target.alive:
                return
            entry = dots[kind]
            target.health.hp -= entry[POWER]
            events.append(DamageTickedEvent(target.eid, entry[POWER], kind))
            entry[TURNS] -= 1
            if entry[TURNS] <= 0:
                del dots[kind]
            if target.health.hp <= 0 and not target.is_player:
                self._death.kill(world, target, events)
