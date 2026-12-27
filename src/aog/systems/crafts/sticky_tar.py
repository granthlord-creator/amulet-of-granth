"""
Classes or Structs:
    StickyTar: Makes every step of an enemy in tar take twice as long.

Purpose:
    This module keeps enemies in the Alchemist's tar long enough for a bomb.
    They can still fight and shoot, because only their feet are stuck.
    Burning tar is just as sticky, so nobody simply walks out of the fire.

Description:
    StickyTar is asked by FloorTraps after each action of an enemy.
    An action that began or ended on tar with a step costs the time of a second step.
    Enemies who are pushed or pulled don't pay, because they didn't walk.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.systems.crafts.constants import BURNING_TAR, TAR
from aog.systems.stats_system import StatsSystem

STICKY = frozenset({TAR, BURNING_TAR})


class StickyTar:
    def __init__(self, stats: StatsSystem) -> None:
        self._stats = stats

    def crossed(
        self, world: World, monster: Entity, start: Point, events: list[BaseEvent]
    ) -> None:
        here = monster.position.point
        if here == start or not monster.alive:
            return
        if any(
            z.effect_key in STICKY and (z.covers(here) or z.covers(start)) for z in world.zones
        ):
            monster.energy.energy -= self._stats.move_time(monster)
