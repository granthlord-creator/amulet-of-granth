"""
Classes or Structs:
    ColdWaveEffect: Moves the priest's spiral outward and chills whoever they reach.

Purpose:
    This module gives the Bone Priest something to do while there is nobody to wake.
    The marked tiles are always the ones the cold reaches next, so a hero can step between waves.
    Killing the priest ends the cold at once.

Description:
    ColdWaveEffect is a Strategy registered with the ZoneEffectRegistry.
    The zone keeps its centre and its step in its data, and its tiles follow from both.
    The first step only warns, because the hero has had no turn yet to move away.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.core.types import Point
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.cold_wave.constants import COLD_ZONE, WAVE_PCT, WAVE_SLOW
from aog.systems.cold_wave.spiral_shape import SpiralShape
from aog.systems.crafts.shield_of_faith import ShieldOfFaith
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class ColdWaveEffect(BaseZoneEffect):
    key = COLD_ZONE

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        priest = world.actor(zone.owner_eid)
        if not zone.data["step"] or priest is None or not priest.alive:
            return
        if ShieldOfFaith.holds_back(world, self._center(zone), priest, victim, "cold", events):
            return
        raw = priest.combat.base_attack * WAVE_PCT // 100
        power = IncomingHitRules.resist_element(raw, "frost", self._stats.derive(victim))
        if power <= 0:
            return
        dealt = self._afflictions.harm(
            world, priest, victim, power, events, "Wave of cold", "frost"
        )
        world.log(f"A wave of cold hits {EchoRules.victim(victim)} for {dealt}.", heard=True)
        self._afflictions.apply_condition(victim, "slowed", WAVE_SLOW, events)

    def on_turn(self, world: World, zone: GroundZone) -> None:
        priest = world.actor(zone.owner_eid)
        if priest is None or not priest.alive:
            zone.turns_left, zone.tiles = 0, ()
            return
        step = int(zone.data["step"]) + 1
        zone.data["step"] = step
        zone.tiles = SpiralShape.tiles(world.game_map, self._center(zone), step)

    @staticmethod
    def _center(zone: GroundZone) -> Point:
        return int(zone.data["x"]), int(zone.data["y"])
