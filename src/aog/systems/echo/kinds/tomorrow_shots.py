"""
Classes or Structs:
    TomorrowShots: What an arrow of a Ranger's Echo does besides its damage.

Purpose:
    This module holds the extra effects that Rangers can learn for their Echo's arrows.
    Arrows can split, pin their target or mark it for the Ranger's own next shots.
    Keeping them apart from RangedHitResolver leaves normal shots untouched.

Description:
    RangedHitResolver calls the landed method after every hit of an Echo from tomorrow.
    A split arrow strikes through the resolver again, with a flag that stops it from splitting.
    The mark is a monster buff, which the resolver reads when the Ranger shoots.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.echo.constants import (
    BARB_TURNS,
    MARKED_LATER,
    MARKED_TURNS,
    SPLIT_SHARE,
)
from aog.systems.ranged.ranged_hit_resolver import RangedHitResolver
from aog.systems.stats_system import StatsSystem

RANGER = "ranger"


class TomorrowShots:
    def __init__(
        self, stats: StatsSystem, afflictions: AfflictionSystem, resolver: RangedHitResolver
    ) -> None:
        self._stats = stats
        self._afflictions = afflictions
        self._resolver = resolver
        resolver.landed = self.landed

    def landed(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        events.append(EchoDeedEvent(RANGER, target.position.point, projectile.origin))
        mods = self._stats.modifiers.of(world.hero)
        if target.alive and mods.has(mk.BARBED_ARROWS):
            self._afflictions.apply_condition(target, "rooted", BARB_TURNS, events)
        if target.alive and mods.has(mk.MARKED_FOR_LATER):
            target.status.buffs[MARKED_LATER] = MARKED_TURNS
            events.append(StatusAppliedEvent(target.eid, MARKED_LATER, MARKED_TURNS))
        if mods.has(mk.SPLIT_ARROWS):
            self._split(world, projectile, target, events)

    def _split(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        near = [
            m
            for m in world.monsters()
            if m is not target and m.position.distance_to(target.position) == 1
        ]
        other = min(near, key=lambda m: (m.health.hp, m.eid), default=None)
        if other is None:
            return
        x, y = other.position.point
        events.append(
            ProjectileImpactedEvent(
                projectile.pid, projectile.payload_key, x, y, other.eid, projectile.color
            )
        )
        self._resolver.strike(world, projectile, other, events, SPLIT_SHARE, split=True)
