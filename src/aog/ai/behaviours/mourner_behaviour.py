"""
Classes or Structs:
    MournerBehaviour: Weeps for the dead around her and keeps away from the hero.

Purpose:
    This module makes a harmless woman the most urgent target of a group.
    The undead near her hit harder for as long as she is there.
    She runs when the hero comes close, so catching her is a decision and not a detour.

Description:
    MournerBehaviour is a Strategy that renews a short buff on every undead friend in range.
    FoeStrength reads the buff for blows, arrows and spells alike.
    It always uses up the action, because she never chases and never strikes.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import GRIEF_RANGE, MOURNER_SHY
from aog.ai.flee_ai import FleeAi
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.constants import MONSTER_BUFFS

UNDEAD = "undead"
GRIEF = "mourned"


class MournerBehaviour(BaseBehaviour):
    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if monster.position.distance_to(world.player.position) <= MOURNER_SHY:
            FleeAi.try_flee(world, monster, events)
        first = False
        for friend in world.monsters():
            if friend is monster or not self._hears(world, monster, friend):
                continue
            first = first or GRIEF not in friend.status.buffs
            friend.status.buffs[GRIEF] = MONSTER_BUFFS[GRIEF].turns
        if first and world.is_visible(*monster.position.point):
            world.log(f"The {monster.name} weeps, and the dead grow stronger.")
        return True

    @staticmethod
    def _hears(world: World, monster: Entity, friend: Entity) -> bool:
        template = world.content.monsters[friend.monster.kind]
        near = friend.position.distance_to(monster.position) <= GRIEF_RANGE
        return near and UNDEAD in template.tags and template.attack > 0
