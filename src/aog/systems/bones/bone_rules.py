"""
Classes or Structs:
    BoneRules: Turns a fallen monster into a pile of bones, and the pile back into a monster.

Purpose:
    This module gives some undead a second life the player can prevent.
    The bones stay a target, so any hit ends the monster for good.
    Each monster rises only once, and only its real death pays experience.

Description:
    BoneRules works on the MonsterComponent, whose kind is swapped for the bone pile and back.
    The BrainComponent remembers the first kind and that the monster has fallen.
    FloorSystem raises leftover bones, because their zone is gone when the player returns.
"""

from __future__ import annotations

from aog.content.constants import RISER
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.bones.constants import (
    BONE_PILE,
    BONES_NAME,
    RISE_COLOR,
    RISE_HEALTH_PCT,
    RISE_TURNS,
    RISE_ZONE,
)
from aog.systems.zones.zone_system import ZoneSystem


class BoneRules:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    @staticmethod
    def is_pile(entity: Entity) -> bool:
        return entity.monster is not None and entity.monster.kind == BONE_PILE

    def collapse(self, world: World, victim: Entity, events: list[BaseEvent]) -> bool:
        """Leave bones instead of dying; False when this monster cannot do so (any more)."""
        monster = victim.monster
        if monster is None or monster.brain.fallen_kind:
            return False
        if RISER not in world.content.monsters[monster.kind].behaviours:
            return False
        monster.brain.fallen_kind, monster.kind = monster.kind, BONE_PILE
        victim.health.hp = 1
        status = victim.status
        status.poison = status.poison_turns = status.bleed = status.bleed_turns = 0
        status.dots.clear()
        status.buffs.clear()
        monster.pastime.settle()
        world.log(f"The {victim.name} falls apart. Its bones still move!", heard=True)
        victim.name += BONES_NAME
        events.append(StatusAppliedEvent(victim.eid, "collapsed", 0))
        tiles = (victim.position.point,)
        self._zones.create(
            world, victim, RISE_ZONE, tiles, RISE_TURNS, events, color=RISE_COLOR
        )
        return True

    @classmethod
    def stand(cls, entity: Entity) -> None:
        """Put the monster back together with part of its health."""
        if not cls.is_pile(entity):
            return
        monster = entity.monster
        assert monster is not None
        monster.kind = monster.brain.fallen_kind
        entity.name = entity.name.removesuffix(BONES_NAME)
        entity.health.hp = max(1, entity.health.base_max_hp * RISE_HEALTH_PCT // 100)
        entity.status.dots.clear()
        entity.status.buffs.clear()
        entity.energy.energy = 0
