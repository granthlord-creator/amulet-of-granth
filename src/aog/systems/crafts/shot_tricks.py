"""
Classes or Structs:
    ShotTricks: Carries out what a Ranger's special arrows do when they hit.

Purpose:
    This module pins, drives back or bounces, depending on the ability that was used.
    Only the first enemy a missile hits is affected, even when it flies on.
    Bosses and other giants are never thrown around.

Description:
    GameRules hands the handlers to RangedSystem, which runs them after the normal damage.
    A bounce is a second strike of the same Projectile, so special arrows work there too.
    A bounce counts the distance of the first hit, because the arrow flew all that way.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.projectile import Projectile
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.projectile_impacted_event import ProjectileImpactedEvent
from aog.systems.abilities.ability_targeting import AbilityTargeting
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.crafts.light_chains import LightChains
from aog.systems.crafts.stun_rules import StunRules
from aog.systems.ranged.constants import (
    BOUNCE_REACH,
    BOUNCE_SHARE,
    BOUNCES,
    DRIVE_SLOW_TURNS,
    DRIVE_STUN_TURNS,
    DRIVE_TILES,
    PIN_TURNS,
)
from aog.systems.ranged.ranged_hit_resolver import RangedHitResolver
from aog.systems.ranged.trick_shot import TrickHandler
from aog.systems.stats_system import StatsSystem
from aog.world.line_of_fire import LineOfFire


class ShotTricks:
    def __init__(
        self, stats: StatsSystem, afflictions: AfflictionSystem, resolver: RangedHitResolver
    ) -> None:
        self._stats = stats
        self._afflictions = afflictions
        self._resolver = resolver
        self.handlers: dict[str, TrickHandler] = {
            "pinning_shot": self._pin,
            "driving_shot": self._drive,
            "ricochet": self._bounce,
        }

    def _pin(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        self._afflictions.apply_condition(target, "rooted", PIN_TURNS, events)

    def _drive(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        if not target.alive:
            return
        if AbilityTargeting.is_heavy(world, target):
            self._afflictions.apply_condition(target, "slowed", DRIVE_SLOW_TURNS, events)
            return
        start, (ox, oy) = target.position.point, projectile.origin
        dx = (start[0] > ox) - (start[0] < ox)
        dy = (start[1] > oy) - (start[1] < oy)
        for _ in range(DRIVE_TILES):
            step = (target.position.x + dx, target.position.y + dy)
            if LightChains.holds(world, target, step):
                break
            if not AbilityTargeting.is_free(world, step):
                StunRules.stun(self._stats, target, DRIVE_STUN_TURNS, events)
                world.log(f"The {target.name} crashes and is dazed!")
                break
            target.position.move_to(*step)
        if target.position.point != start:
            events.append(EntityMovedEvent(target.eid, *start))

    def _bounce(
        self, world: World, projectile: Projectile, target: Entity, events: list[BaseEvent]
    ) -> None:
        first = here = target.position.point
        for _ in range(BOUNCES):
            other = self._next(world, projectile, here)
            if other is None:
                return
            here = other.position.point
            projectile.hit_eids.append(other.eid)
            events.append(
                ProjectileImpactedEvent(
                    projectile.pid, projectile.payload_key, *here, other.eid, projectile.color
                )
            )
            self._resolver.strike(world, projectile, other, events, BOUNCE_SHARE, first)

    @staticmethod
    def _next(world: World, projectile: Projectile, here: Point) -> Entity | None:
        """The nearest enemy the arrow has not hit yet and can reach from here."""
        near = []
        for foe in world.monsters():
            x, y = foe.position.point
            distance = max(abs(x - here[0]), abs(y - here[1]))
            if foe.eid in projectile.hit_eids or distance > BOUNCE_REACH or not world.spotted(foe):
                continue
            if LineOfFire.clear_shot(world.game_map, here, (x, y), BOUNCE_REACH):
                near.append((distance, foe.eid, foe))
        return min(near, key=lambda entry: entry[:2])[2] if near else None
