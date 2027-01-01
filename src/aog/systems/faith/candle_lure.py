"""
Classes or Structs:
    CandleLure: Walks enemies that aren't fighting to Aldren's candle.

Purpose:
    This module makes a small light in the dark hard to resist.
    It pulls patrols and workers away from where the hero wants to go.
    Nobody who has noticed the hero cares about a candle.

Description:
    CandleLure spends the patrol action of an enemy, before its usual pastime gets the turn.
    Sleepers and bosses are left alone, and whoever arrives simply stays by the light.
    The path comes from the same search that hunting monsters use.
"""

from __future__ import annotations

from aog.ai.path_finder import PathFinder
from aog.content.constants import SLEEPING
from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.faith.constants import CANDLE, CANDLE_LURE


class CandleLure:
    @staticmethod
    def _light(world: World, monster: Entity) -> Point | None:
        """The nearest candle this monster falls for."""
        if monster.monster is None or BossRules.is_boss(monster):
            return None
        if monster.monster.pastime.kind == SLEEPING or "rooted" in monster.status.buffs:
            return None
        x, y = monster.position.point
        spots = [z.tiles[0] for z in world.zones if z.effect_key == CANDLE and z.tiles]
        far = [(max(abs(s[0] - x), abs(s[1] - y)), s) for s in spots]
        near = [entry for entry in far if entry[0] <= CANDLE_LURE]
        return min(near)[1] if near else None

    @classmethod
    def walk(cls, world: World, monster: Entity, events: list[BaseEvent]) -> bool:
        """Spend one action on the way to the light; False when there is none."""
        spot = cls._light(world, monster) if world.zones else None
        if spot is None or monster.monster is None:
            return False
        monster.monster.pastime.settle()
        here = monster.position.point
        if max(abs(here[0] - spot[0]), abs(here[1] - spot[1])) <= 1:
            return True
        others = [m.position.point for m in world.monsters() if m is not monster]
        path = PathFinder.path(world.game_map.walkable, here, spot, others)
        if path and world.blocker_at(*path[0]) is None:
            events.append(EntityMovedEvent(monster.eid, *here))
            monster.position.move_to(*path[0])
        return True
