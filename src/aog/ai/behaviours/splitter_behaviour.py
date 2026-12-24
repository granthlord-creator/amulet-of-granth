"""
Classes or Structs:
    SplitterBehaviour: Turns a slime that was hit hard into two smaller ones.

Purpose:
    This module makes slimes answer heavy blows.
    Many light hits, fire or a killing blow all avoid the split.
    The two halves share the health that was left, so splitting never heals a slime.

Description:
    SplitterBehaviour is a Strategy that MonsterBrain runs for the splitter behaviour.
    It compares the health with the value it stored in the BrainComponent on its last action.
    The slime itself becomes the first small one and MonsterFactory makes the second beside it.
"""
from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import SMALL_SLIME, SPLIT_HURT_PCT
from aog.ai.flee_ai import NEIGHBOURS
from aog.components.combat_stats_component import CombatStatsComponent
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.factories.monster_factory import MonsterFactory


class SplitterBehaviour(BaseBehaviour):
    def __init__(self, monsters: MonsterFactory) -> None:
        self._monsters = monsters

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        assert monster.monster is not None
        brain, health, status = monster.monster.brain, monster.health, monster.status
        lost = (brain.last_health or health.base_max_hp) - health.hp
        brain.last_health = health.hp
        burning = "burn" in status.dots or "scorched" in status.buffs
        if burning or health.hp < 2 or lost * 100 < health.base_max_hp * SPLIT_HURT_PCT:
            return False
        spot = self._free_spot(world, monster)
        if spot is None:
            return False
        self._split(world, monster, spot, events)
        return True

    def _split(self, world: World, monster: Entity, spot: Point, events: list[BaseEvent]) -> None:
        assert monster.monster is not None
        eid = max(e.eid for e in world.entities) + 1
        twin = self._monsters.create(SMALL_SLIME, world.floor, spot, eid)
        half = monster.health.hp // 2
        twin.health.hp = twin.health.base_max_hp = half
        monster.health.hp = monster.health.base_max_hp = monster.health.hp - half
        twin.awareness.notice(world.player.position.point)
        monster.monster.kind, monster.name = SMALL_SLIME, twin.name
        stats = twin.combat
        monster.combat = CombatStatsComponent(stats.base_attack, stats.base_defense)
        world.entities.append(twin)
        events.append(StatusAppliedEvent(monster.eid, "split", 0))
        if world.spotted(monster):
            world.log("The slime splits in two!", heard=True)

    @staticmethod
    def _free_spot(world: World, monster: Entity) -> Point | None:
        for dx, dy in NEIGHBOURS:
            x, y = monster.position.x + dx, monster.position.y + dy
            if not world.game_map.in_bounds(x, y) or not world.game_map.walkable[x, y]:
                continue
            taken = any(e.position.point == (x, y) for e in world.party())
            if not taken and world.blocker_at(x, y) is None:
                return x, y
        return None
