"""
Classes or Structs:
    ChargeZoneEffect: Runs a monster down its marked lane when the warning is over.

Purpose:
    This module resolves the charge that a monster announced a turn ahead.
    Whoever still stands in the lane takes a heavy hit that cannot be dodged.
    A charge that finds nobody costs the monster its next turn.

Description:
    ChargeZoneEffect is a Strategy registered with the ZoneEffectRegistry.
    It walks the lane tile by tile and stops at the hero, another monster or the end.
    Killing, freezing, rooting or scaring the monster in time stops the charge.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.entity_moved_event import EntityMovedEvent
from aog.events.status_applied_event import StatusAppliedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.charges.constants import CHARGE_PCT, CHARGE_ZONE, OFF_BALANCE_TIME
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect

STOPPERS: frozenset[str] = frozenset({"frozen", "rooted", "chained", "fear"})


class ChargeZoneEffect(BaseZoneEffect):
    key = CHARGE_ZONE

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The monster is still lowering its head."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        runner = world.actor(zone.owner_eid)
        if runner is None or not runner.alive or STOPPERS & runner.status.buffs.keys():
            return
        if runner.position.point != (zone.data["x"], zone.data["y"]):
            return
        victim = self._run(world, zone, runner, events)
        if victim is None:
            runner.energy.energy -= OFF_BALANCE_TIME
            events.append(StatusAppliedEvent(runner.eid, "off_balance", 0))
            if world.spotted(runner):
                world.log(f"The {runner.name} charges past and stumbles!", heard=True)
            return
        NoiseSystem.ring(world, victim.position.point, events)
        raw = runner.combat.base_attack * CHARGE_PCT // 100
        power = IncomingHitRules.blow(raw, "", self._stats.derive(victim))
        dealt = self._afflictions.harm(world, runner, victim, power, events)
        hit = f"The {runner.name} charges into {EchoRules.victim(victim)} for {dealt}!"
        world.log(hit, heard=True)

    @staticmethod
    def _run(
        world: World, zone: GroundZone, runner: Entity, events: list[BaseEvent]
    ) -> Entity | None:
        """Move the monster down the lane; returns the party member it ran into."""
        start = goal = runner.position.point
        struck = None
        for tile in zone.tiles:
            struck = next((e for e in world.party() if e.position.point == tile), None)
            if struck is not None or world.blocker_at(*tile) is not None:
                break
            goal = tile
        if goal != start:
            events.append(EntityMovedEvent(runner.eid, *start))
            runner.position.move_to(*goal)
        return struck
