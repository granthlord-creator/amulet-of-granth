"""
Classes or Structs:
    ChampionEndings: What happens when a Champion falls.

Purpose:
    This module covers the powers that answer a Champion's death.
    A timeworn one takes its death back once, and a volatile one bursts shortly after.
    Stolen Sands return on their own, because only living thieves hold them.

Description:
    ChampionEndings is a service asked by the DeathSystem before and after a kill.
    The rewind uses the oldest remembered moment, with health limited to half of the maximum.
    The burst is a ground zone, so its tiles can be seen and avoided.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.world import World
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.champions.champion_rules import ChampionRules
from aog.systems.champions.constants import (
    BURST_COLOR,
    BURST_RADIUS,
    BURST_TURNS,
    BURST_ZONE,
    REWIND_HEALTH_PCT,
)
from aog.systems.zones.zone_system import ZoneSystem


class ChampionEndings:
    def __init__(self, zones: ZoneSystem) -> None:
        self._zones = zones

    @staticmethod
    def takes_back(world: World, victim: Entity, events: list[BaseEvent]) -> bool:
        """Timeworn: undo this death once; True when the Champion stands again."""
        champion = victim.monster.champion if victim.monster is not None else None
        if champion is None or not champion.has("timeworn") or champion.returned:
            return False
        champion.returned = True
        limit = max(1, victim.health.base_max_hp * REWIND_HEALTH_PCT // 100)
        point, health = champion.past[0] if champion.past else (victim.position.point, limit)
        champion.past = ()
        if world.blocker_at(*point) is None:
            victim.position.move_to(*point)
        victim.health.hp = max(1, min(health, limit))
        status = victim.status
        status.poison = status.poison_turns = status.bleed = status.bleed_turns = 0
        status.dots.clear()
        status.buffs.clear()
        victim.energy.energy = 0
        world.log(f"Time turns back for the {victim.name}!", heard=True)
        events.append(StatusAppliedEvent(victim.eid, "took_back", 0))
        return True

    def after(self, world: World, victim: Entity, events: list[BaseEvent]) -> None:
        if not ChampionRules.has(victim, "volatile"):
            return
        world.log(f"The remains of the {victim.name} swell up. Get away!", heard=True)
        tiles = self._around(victim.position.point)
        self._zones.create(
            world, victim, BURST_ZONE, tiles, BURST_TURNS, events, color=BURST_COLOR
        )

    @staticmethod
    def _around(point: Point) -> tuple[Point, ...]:
        reach = range(-BURST_RADIUS, BURST_RADIUS + 1)
        return tuple((point[0] + dx, point[1] + dy) for dx in reach for dy in reach)
