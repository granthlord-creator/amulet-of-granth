"""
Classes or Structs:
    CourtMuster: Lets the dead climb out of the Queen's coffins.

Purpose:
    This module fills the hall with the Queen's army.
    Waves come out of all coffins at once, and crawlers out of one.
    Everyone who appears already knows where the hero is.

Description:
    CourtMuster is a Factory step on top of the MonsterFactory.
    It looks for the nearest free tile around a coffin and gives new monsters the next free id.
    Unpaid monsters are marked as summoned, so they give no experience and no loot.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.coffin_opened_event import CoffinOpenedEvent
from aog.factories.monster_factory import MonsterFactory
from aog.systems.court.constants import CRAWL_REACH


class CourtMuster:
    def __init__(self, monsters: MonsterFactory) -> None:
        self._monsters = monsters

    def wave(
        self,
        world: World,
        kinds: tuple[str, ...],
        coffins: list[Point],
        paid: bool,
        events: list[BaseEvent],
    ) -> None:
        """Deal a wave out over the standing coffins."""
        for index, kind in enumerate(kinds):
            self.raise_one(world, kind, coffins[index % len(coffins)], paid, events)

    def raise_one(
        self, world: World, kind: str, coffin: Point, paid: bool, events: list[BaseEvent]
    ) -> Entity | None:
        spot = self._free_spot(world, coffin)
        if spot is None:
            return None
        fresh = self._monsters.create(kind, spot, max(e.eid for e in world.entities) + 1)
        assert fresh.monster is not None
        fresh.monster.summoned = not paid
        fresh.awareness.notice(world.player.position.point)
        world.entities.append(fresh)
        events.append(CoffinOpenedEvent(*coffin))
        return fresh

    @staticmethod
    def _free_spot(world: World, coffin: Point) -> Point | None:
        """The nearest free tile, first in front of the coffin."""
        x, y = coffin
        reach = range(-CRAWL_REACH, CRAWL_REACH + 1)
        steps = sorted(
            ((dx, dy) for dx in reach for dy in reach), key=lambda d: (d[0] ** 2 + d[1] ** 2, -d[1])
        )
        for dx, dy in steps:
            spot = (x + dx, y + dy)
            if not world.game_map.in_bounds(*spot) or not world.game_map.walkable[spot]:
                continue
            taken = any(e.position.point == spot for e in world.party())
            if not taken and world.blocker_at(*spot) is None:
                return spot
        return None
