"""
Classes or Structs:
    TurnedAi: Behaviour of an enemy that attacks its own friends.

Purpose:
    This module lets a Monk make the enemies fight each other.
    A pressured enemy walks up to its nearest ally and hits it as hard as it would hit the hero.
    Whoever dies that way counts as the hero's kill.

Description:
    TurnedAi is a small Strategy that MonsterBrain asks before any other behaviour.
    The try_act method returns False when the monster has nobody to turn on.
    FlowingWater deals the damage, because it already lets enemies hurt each other.
"""

from __future__ import annotations

from aog.ai.chase_ai import ChaseAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_system import CombatSystem
from aog.systems.crafts.pressure_rules import PressureRules


class TurnedAi:
    def __init__(self, combat: CombatSystem) -> None:
        self._combat = combat

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        ally = PressureRules.ally(world, monster)
        if ally is None:
            return False
        assert monster.monster is not None
        monster.monster.brain.interrupt()
        if monster.position.distance_to(ally.position) <= 1:
            power = monster.combat.base_attack + world.rng.randint(0, 2)
            dealt = self._combat.flow.hurt(world, world.player, ally, power, events, monster)
            world.log(f"The {monster.name} turns on the {ally.name} for {dealt}!", heard=True)
        elif "rooted" not in monster.status.buffs:
            ChaseAi.step_toward(world, monster, ally.position.point, events)
        return True
