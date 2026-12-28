"""
Classes or Structs:
    NetterBehaviour: Holds the hero with a net while the netter's friends close in.

Purpose:
    This module makes an orc who is only dangerous together with others.
    His net keeps the hero in place, and he stays behind his friends meanwhile.
    Once he is alone he gives that up and fights like any other orc.

Description:
    NetterBehaviour is a Strategy that uses the retreat and the caster of the shooters.
    It only holds back while an awake friend is near enough to use the opening.
    Otherwise it leaves the action to the chase, so he never stands around doing nothing.
"""

from __future__ import annotations

from aog.ai.behaviours.base_behaviour import BaseBehaviour
from aog.ai.behaviours.constants import NET_FRIENDS_RANGE
from aog.ai.behaviours.shooter_behaviour import ShooterBehaviour
from aog.ai.monster_caster_protocol import MonsterCasterProtocol
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World


class NetterBehaviour(BaseBehaviour):
    def __init__(self, caster: MonsterCasterProtocol) -> None:
        self._shooter = ShooterBehaviour(caster)

    def try_act(self, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        if not self._has_friends(world, monster):
            return False
        return self._shooter.try_act(world, monster, events)

    @staticmethod
    def _has_friends(world: World, monster: Entity) -> bool:
        return any(
            m is not monster
            and m.awareness.aware
            and m.monster.kind != monster.monster.kind
            and m.position.distance_to(monster.position) <= NET_FRIENDS_RANGE
            for m in world.monsters()
        )
