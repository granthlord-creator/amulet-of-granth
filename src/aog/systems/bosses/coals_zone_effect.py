"""
Classes or Structs:
    CoalsZoneEffect: Sets fire to everyone standing in spilled coals.

Purpose:
    This module makes the coals of a kicked brazier burn.
    Burning hurts the hero too, so the spill has to be aimed.
    On a troll the fire matters most because it stops the healing.

Description:
    CoalsZoneEffect is a Strategy registered with the ZoneEffectRegistry.
    Each turn in the coals starts or refreshes a burn that outlasts the zone.
    The hero's fire resistance weakens the burn like that of any fire spell.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.bosses.constants import (
    BURN_TURNS,
    CHARRED_TURNS,
    COALS_MONSTER_POWER,
    COALS_ZONE,
)
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.wound_rules import WoundRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class CoalsZoneEffect(BaseZoneEffect):
    key = COALS_ZONE

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        power = COALS_MONSTER_POWER
        if victim.is_player:
            power = IncomingHitRules.lingering(
                zone.power, "burn", victim, self._stats.derive(victim)
            )
        else:
            victim.status.buffs["scorched"] = CHARRED_TURNS
        WoundRules.infect(world, victim, "burn", world.actor(zone.owner_eid))
        self._afflictions.apply_dot(victim, "burn", power, BURN_TURNS, events)
