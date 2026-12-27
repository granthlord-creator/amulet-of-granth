"""
Classes or Structs:
    BlindAi: Lets a blinded monster grope about.

Purpose:
    This module keeps an enemy with a falcon in its face from finding the hero.
    It walks to the place where it last saw the hero and then stands there, lost.
    Whoever stays right next to it can still be hit.

Description:
    BlindAi replaces every behaviour, so a blinded monster can't shoot, cast or charge.
    The goal was written down when the blindness began, because pain tells it nothing new.
    MonsterBrain asks it only for blinded monsters that are not running away in fear.
"""

from __future__ import annotations

from aog.ai.base_monster_ai import BaseMonsterAi
from aog.ai.chase_ai import ChaseAi
from aog.ai.close_quarters import CloseQuarters
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.combat_system import CombatSystem


class BlindAi(BaseMonsterAi):
    def __init__(self, combat: CombatSystem) -> None:
        self._combat = combat

    def act(self, world: World, monster: Entity, events: list[BaseEvent]) -> None:
        assert monster.monster is not None
        monster.monster.brain.interrupt()
        player, awareness = world.player, monster.awareness
        if monster.position.distance_to(player.position) <= 1:
            strength = CloseQuarters.blow_pct(world, monster)
            if strength:
                self._combat.monster_attack(world, monster, player, events, strength)
            return
        goal = awareness.blind_goal
        if goal is None or goal == monster.position.point:
            awareness.blind_goal = None
        elif "rooted" not in monster.status.buffs:
            ChaseAi.step_toward(world, monster, goal, events)
