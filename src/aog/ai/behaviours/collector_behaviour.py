"""
Classes or Structs:
    CollectorBehaviour: Eats the bodies on the ground and grows with each one.

Purpose:
    This module turns every kill beside a Bone Collector into a race.
    He goes for bodies even when he is healthy, and each one makes him stronger for good.
    A hero who breaks the bodies first keeps him small.

Description:
    CollectorBehaviour is a Strategy that shares the walk to a body with the ghoul's behaviour.
    The BrainComponent counts the meals, and after the last one he only fights.
    With the hero right beside him he only eats what lies within reach, instead of striking.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.body_seeker import BodySeeker
from aog.ai.behaviours.constants import (
    COLLECT_RANGE,
    MEAL_ATTACK,
    MEAL_HEALTH_PCT,
    MOST_MEALS,
)
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_healed_event import EntityHealedEvent
from aog.systems.remains.remains_rules import RemainsRules


class CollectorBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if monster.monster.brain.meals >= MOST_MEALS:
            return False
        meal = BodySeeker.nearest(world, monster, COLLECT_RANGE)
        if meal is None:
            return False
        if meal.position.distance_to(monster.position) <= 1:
            self._eat(world, monster, meal, events)
            return True
        if monster.position.distance_to(world.player.position) <= 1:
            return False
        return BodySeeker.approach(world, monster, meal, COLLECT_RANGE, events)

    @staticmethod
    def _eat(world: World, monster: Entity, meal: Entity, events: list[BaseEvent]) -> None:
        brain, health = monster.monster.brain, monster.health
        # Each meal adds a share of his first health, so the third is worth as much as the first.
        first = health.base_max_hp * 100 // (100 + MEAL_HEALTH_PCT * brain.meals)
        grown = first * MEAL_HEALTH_PCT // 100
        brain.meals += 1
        health.base_max_hp += grown
        health.hp += grown
        monster.combat.base_attack += MEAL_ATTACK
        RemainsRules.clear(meal)
        events.append(EntityHealedEvent(monster.eid, grown))
        if world.spotted(monster):
            world.log(f"The {monster.name} eats a body and grows stronger.", heard=True)
