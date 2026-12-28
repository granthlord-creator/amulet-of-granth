"""
Classes or Structs:
    FeederBehaviour: Strategy for a ghoul that heals by eating bodies.

Purpose:
    This module makes every body on the ground a meal for a wounded ghoul.
    It gives the player a second reason to smash bodies, even without a priest nearby.
    A ghoul that walks off to eat also gives the player a moment to breathe.

Description:
    FeederBehaviour is a Strategy that only acts while the ghoul is hurt enough.
    BodySeeker walks it to the nearest reachable body, and it eats from the tile beside it.
    RemainsRules clears the eaten body, so it can no longer be raised.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.body_seeker import BodySeeker
from aog.ai.behaviours.constants import FEED_BELOW_PCT, FEED_PCT, FEED_RANGE
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.remains.remains_rules import RemainsRules


class FeederBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        health, position = monster.health, monster.position
        if health.hp * 100 > health.base_max_hp * FEED_BELOW_PCT:
            return False
        meal = BodySeeker.nearest(world, monster, FEED_RANGE)
        if meal is None:
            return False
        if meal.position.distance_to(position) <= 1:
            self._eat(world, monster, meal, events)
            return True
        return BodySeeker.approach(world, monster, meal, FEED_RANGE, events)

    @staticmethod
    def _eat(world: World, monster: Entity, meal: Entity, events: list[BaseEvent]) -> None:
        health = monster.health
        healed = min(health.base_max_hp - health.hp, health.base_max_hp * FEED_PCT // 100)
        health.hp += healed
        RemainsRules.clear(meal)
        events.append(EntityHealedEvent(monster.eid, healed))
        if world.spotted(monster):
            world.log(f"The {monster.name} feeds on a body and heals {healed}.", heard=True)
