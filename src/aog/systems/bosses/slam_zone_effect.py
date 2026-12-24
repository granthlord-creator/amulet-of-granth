"""
Classes or Structs:
    SlamZoneEffect: Lands the boss's club on the marked tiles when they run out.

Purpose:
    This module resolves the heavy blow a boss announces a turn ahead.
    No dodge or shield helps against it, only leaving the marked tiles.
    Freezing or killing the boss in time also stops it.

Description:
    SlamZoneEffect is a Strategy registered with the ZoneEffectRegistry.
    It does nothing while the zone waits and hits the whole party on expiry.
    The hero's Defense softens the blow like any other melee hit.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.bosses.constants import SLAM_PCT, SLAM_ZONE
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class SlamZoneEffect(BaseZoneEffect):
    key = SLAM_ZONE

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The club is still in the air."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        boss = world.actor(zone.owner_eid)
        if boss is None or not boss.alive or "frozen" in boss.status.buffs:
            return
        NoiseSystem.ring(world, zone.tiles[0], events)
        for victim in world.party():
            if zone.covers(victim.position.point):
                raw = boss.combat.base_attack * SLAM_PCT // 100
                power = IncomingHitRules.blow(raw, "", self._stats.derive(victim))
                dealt = self._afflictions.harm(world, boss, victim, power, events)
                hit = f"{boss.name}'s club crushes {EchoRules.victim(victim)} for {dealt}!"
                world.log(hit, heard=True)
