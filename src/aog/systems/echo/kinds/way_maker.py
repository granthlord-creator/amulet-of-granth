"""
Classes or Structs:
    WayMaker: Throws enemies out of the way of a Paladin's Echo.

Purpose:
    This module is the Make Way talent, which turns the pilgrimage into a charge.
    Everyone in front of the Echo loses a turn, and most of them are pushed aside.
    Bosses, Trolls and Ogres stand their ground and only lose the turn.

Description:
    WayMaker is stateless and works on the three tiles in front of a single step.
    The best free tile is the one farthest from the line that the Echo walks on.
    StunRules takes the turn away, so champions resist it as they resist any stun.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.echo.constants import MAKE_WAY_TURNS
from aog.systems.stats_system import StatsSystem


class WayMaker:
    @classmethod
    def clear(
        cls, world: World, stats: StatsSystem, here: Point, step: Point, events: list[BaseEvent]
    ) -> None:
        front = cls.front(here, step)
        for foe in sorted(world.monsters(), key=lambda m: m.eid):
            if foe.position.point not in front:
                continue
            StunRules.stun(stats, foe, MAKE_WAY_TURNS, events)
            if not AbilityTargeting.is_heavy(world, foe):
                cls._throw(world, foe, here, step, events)

    @staticmethod
    def front(here: Point, step: Point) -> frozenset[Point]:
        """The tile of the step and the two beside it."""
        (x, y), (dx, dy) = here, (step[0] - here[0], step[1] - here[1])
        if dx and dy:
            return frozenset({step, (x + dx, y), (x, y + dy)})
        return frozenset({step, (step[0] + dy, step[1] + dx), (step[0] - dy, step[1] - dx)})

    @staticmethod
    def _throw(
        world: World, foe: Entity, here: Point, step: Point, events: list[BaseEvent]
    ) -> None:
        dx, dy = step[0] - here[0], step[1] - here[1]

        def aside(tile: Point) -> int:
            return abs((tile[0] - here[0]) * dy - (tile[1] - here[1]) * dx)

        x, y = start = foe.position.point
        around = [(x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        free = [t for t in around if AbilityTargeting.is_free(world, t)]
        best = max(free, key=lambda t: (aside(t), t), default=start)
        if aside(best) > aside(start):
            foe.position.move_to(*best)
            events.append(EntityMovedEvent(foe.eid, *start))
