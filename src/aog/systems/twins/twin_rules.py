"""
Classes or Structs:
    TwinRules: Lets a fallen Grave Twin wait for its other half.

Purpose:
    This module makes two weak fighters into one puzzle.
    Killing one of them only buys a few turns, and only both together stay dead.
    The body on the ground can't be broken, eaten or raised by anybody else.

Description:
    TwinRules is a domain service that the DeathSystem asks before a twin really dies.
    A fallen twin is a dead entity with the fallen flag, and a ground zone counts its turns.
    Experience and loot of both are paid out when the second one falls.
"""

from __future__ import annotations

from aog.components.status_component import StatusComponent
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_died_event import EntityDiedEvent
from aog.systems.twins.constants import (
    RETURN_COLOR,
    RETURN_HEALTH_PCT,
    RETURN_TURNS,
    TWIN_ZONE,
)
from aog.systems.zones.zone_system import ZoneSystem


class TwinRules:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    @staticmethod
    def is_down(entity: Entity) -> bool:
        return entity.monster is not None and entity.monster.fallen

    @staticmethod
    def partner(world: World, twin: Entity) -> Entity | None:
        """The other twin, dead or alive."""
        other = twin.monster.brain.twin if twin.monster is not None else 0
        return world.actor(other) if other else None

    def falls_for_now(self, world: World, victim: Entity, events: list[BaseEvent]) -> bool:
        """Lay a twin down while the other one stands; False when it dies for good."""
        other = self.partner(world, victim)
        if other is None or not other.alive:
            return False
        victim.health.hp, victim.alive = 0, False
        victim.monster.fallen = True
        events.append(EntityDiedEvent(victim.eid))
        world.log(f"The {victim.name} falls, but the other one calls it back!", heard=True)
        tiles = (victim.position.point,)
        self._zones.create(
            world, victim, TWIN_ZONE, tiles, RETURN_TURNS, events, color=RETURN_COLOR
        )
        return True

    @classmethod
    def lost_with(cls, world: World, victim: Entity) -> list[Entity]:
        """The fallen twin that nobody can call back any more."""
        other = cls.partner(world, victim)
        if other is None or not cls.is_down(other):
            return []
        other.monster.fallen = False
        gone = [z for z in world.zones if z.effect_key == TWIN_ZONE and z.owner_eid == other.eid]
        for zone in gone:
            world.zones.remove(zone)
        return [other]

    @classmethod
    def stand(cls, twin: Entity) -> None:
        """Get up with part of the health and without any old effects."""
        twin.monster.fallen, twin.alive = False, True
        twin.health.hp = max(1, twin.health.base_max_hp * RETURN_HEALTH_PCT // 100)
        twin.status, twin.energy.energy = StatusComponent(), 0

    @classmethod
    def reunite(cls, monsters: list[Entity]) -> None:
        """Nobody stays down while the hero is on another floor."""
        taken = {m.position.point for m in monsters if m.alive}
        for monster in monsters:
            if cls.is_down(monster) and monster.position.point not in taken:
                cls.stand(monster)
