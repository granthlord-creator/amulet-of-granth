"""
Classes or Structs:
    BarbedArrows: What an arrow of a Ranger's Echo does besides its damage.

Purpose:
    This module shows the way of every arrow from tomorrow and pins its target when barbed.
    Only the Echo's own arrows do this, never the Ranger's.
    Keeping it apart from RangedHitResolver leaves normal shots untouched.

Description:
    RangedHitResolver calls the landed method after every hit of an Echo from tomorrow.
    The event carries the whole flight path, because the arrows fly around corners.
    The pin is the normal rooted condition, so bosses and champions shorten it as usual.
"""

from __future__ import annotations

from aog.content import modifier_keys as mk
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.events.echo_deed_event import EchoDeedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.echo.constants import BARB_TURNS
from aog.systems.ranged.ranged_hit_resolver import RangedHitResolver
from aog.systems.stats_system import StatsSystem

RANGER = "ranger"


class BarbedArrows:
    def __init__(
        self, stats: StatsSystem, afflictions: AfflictionSystem, resolver: RangedHitResolver
    ) -> None:
        self._stats = stats
        self._afflictions = afflictions
        resolver.landed = self.landed

    def landed(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        way = (projectile.origin, *projectile.path)
        events.append(EchoDeedEvent(RANGER, target.position.point, projectile.origin, way))
        if target.alive and self._stats.modifiers.of(world.hero).has(mk.BARBED_ARROWS):
            self._afflictions.apply_condition(target, "rooted", BARB_TURNS, events)
