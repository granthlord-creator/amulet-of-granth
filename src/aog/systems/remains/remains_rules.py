"""
Classes or Structs:
    RemainsRules: Leaves bodies behind and lets them be smashed, eaten or raised.

Purpose:
    This module makes a kill in the Crypts unfinished business.
    A body does nothing by itself, but a priest's bell can bring it back once.
    The player decides whether destroying it is worth a turn.

Description:
    RemainsRules is a domain service used by DeathSystem, MoveCommand and the monster behaviours.
    It marks the dead entity itself as a body, and raising swaps in fresh components from the
    MonsterFactory. A risen monster never leaves another body.
"""

from __future__ import annotations

from aog.components.brain_component import BrainComponent
from aog.components.pastime_component import PastimeComponent
from aog.components.status_component import StatusComponent
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.remains_smashed_event import RemainsSmashedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.factories.monster_factory import MonsterFactory
from aog.systems.remains.constants import RAISED_HEALTH_PCT, RISE_REACH, RISEN_PREFIX


class RemainsRules:
    def __init__(self, monsters: MonsterFactory) -> None:
        self._monsters = monsters

    @staticmethod
    def leave(world: World, victim: Entity) -> None:
        """Turn a slain monster into a body, where the dead find no rest."""
        monster = victim.monster
        if monster is None or monster.raised or not world.content.biome_of(world.floor).restless:
            return
        if world.game_map.walkable[victim.position.point]:
            monster.remains = world.content.monsters[monster.kind].remains

    @classmethod
    def smash(cls, world: World, point: Point, events: list[BaseEvent]) -> bool:
        """Destroy the bodies on a tile for good; False when there are none."""
        found = [body for body in world.remains() if body.position.point == point]
        for body in found:
            cls.clear(body)
        if not found:
            return False
        world.log("You break the body apart. It won't rise again.")
        events.append(RemainsSmashedEvent(*point))
        return True

    @staticmethod
    def clear(body: Entity) -> None:
        assert body.monster is not None
        body.monster.remains = ""

    def raise_body(self, world: World, body: Entity, events: list[BaseEvent]) -> bool:
        """Stand a body up as its risen kind; False when there is no room for it."""
        spot = self._room(world, body.position.point)
        if body.monster is None or spot is None:
            return False
        kind, monster = body.monster.remains, body.monster
        fresh = self._monsters.create(kind, spot, body.eid)
        body.name = RISEN_PREFIX + fresh.name.removeprefix(RISEN_PREFIX)
        body.position.move_to(*spot)
        body.health, body.combat = fresh.health, fresh.combat
        body.health.hp = max(1, body.health.base_max_hp * RAISED_HEALTH_PCT // 100)
        body.status, body.energy.energy = StatusComponent(), 0
        monster.kind, monster.remains, monster.raised = kind, "", True
        monster.champion, monster.carried, monster.purse = None, "", 0
        monster.brain, monster.pastime = BrainComponent(fallen_kind=kind), PastimeComponent()
        body.alive = True
        body.awareness.notice(world.player.position.point)
        events.append(StatusAppliedEvent(body.eid, "risen", 0))
        return True

    @staticmethod
    def _room(world: World, point: Point) -> Point | None:
        """The body's own tile, or a free one beside it when somebody stands there."""
        x, y = point
        reach = range(-RISE_REACH, RISE_REACH + 1)
        steps = [(dx, dy) for dx in reach for dy in reach]
        near = sorted(steps, key=lambda d: d[0] ** 2 + d[1] ** 2)
        for dx, dy in near:
            spot = (x + dx, y + dy)
            if not world.game_map.in_bounds(*spot) or not world.game_map.walkable[spot]:
                continue
            if world.blocker_at(*spot) is None:
                return spot
        return None
