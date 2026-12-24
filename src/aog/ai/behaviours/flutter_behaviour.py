"""
Classes or Structs:
    FlutterBehaviour: Bites the player and then flies a few steps away.

Purpose:
    This module makes bats hard to pin down in the open.
    A bat strikes, leaves reach and comes back, so waiting for it is better than chasing it.
    A bat with nowhere to fly stays and fights.

Description:
    FlutterBehaviour is a Strategy that MonsterBrain runs for the flutter behaviour.
    Its bites go through CombatSystem and its flight through FleeAi.
    The steps left to fly live in the BrainComponent, so rewinding restores them.
"""
from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import FLUTTER_STEPS
from aog.ai.flee_ai import FleeAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_system import CombatSystem


class FlutterBehaviour(BaseBehaviour):
    def __init__(self, combat: CombatSystem) -> None:
        self._combat = combat

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain = monster.monster.brain
        if brain.flutter > 0:
            brain.flutter -= 1
            if FleeAi.try_flee(world, monster, events):
                return True
            brain.flutter = 0
        if monster.position.distance_to(world.player.position) > 1:
            return False
        self._combat.monster_attack(world, monster, world.player, events)
        brain.flutter = FLUTTER_STEPS
        return True
