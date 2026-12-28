"""
Classes or Structs:
    SlamZoneEffect: Lands a huge monster's blow on the marked tiles when they run out.

Purpose:
    This module resolves the heavy blow that a boss or an Ogre announces a turn ahead.
    No dodge or shield helps against it, only leaving the marked tiles.
    Freezing or killing the monster in time also stops it.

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
from aog.systems.bosses.boss_rules import BossRules
from aog.systems.bosses.constants import SLAM_ZONE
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
        """The blow is still in the air."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        giant = world.actor(zone.owner_eid)
        if giant is None or not giant.alive or "frozen" in giant.status.buffs:
            return
        NoiseSystem.ring(world, giant.position.point, events)
        who = f"{giant.name}'s club" if BossRules.is_boss(giant) else f"The {giant.name}"
        for victim in world.party():
            if zone.covers(victim.position.point):
                raw = giant.combat.base_attack * zone.power // 100
                power = IncomingHitRules.blow(raw, "", self._stats.derive(victim))
                dealt = self._afflictions.harm(world, giant, victim, power, events, "Slam")
                hit = f"{who} crushes {EchoRules.victim(victim)} for {dealt}!"
                world.log(hit, heard=True)
