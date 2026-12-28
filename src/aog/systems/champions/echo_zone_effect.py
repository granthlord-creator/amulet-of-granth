"""
Classes or Structs:
    EchoZoneEffect: The second strike of an echoing Champion.

Purpose:
    This module makes standing still against an echoing Champion a mistake.
    The marked tile is struck a turn after the first blow, whether that one hit or missed.
    Killing the Champion first also ends its echoes.

Description:
    EchoZoneEffect is a Strategy registered in the ZoneEffectRegistry.
    The blow uses the Champion's attack against Defense, and moving away always avoids it.
    Damage goes through the AfflictionSystem, which handles shields and death.
"""

from __future__ import annotations

from aog.content.content_registry import ContentRegistry
from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.champions.constants import ECHO_ZONE
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class EchoZoneEffect(BaseZoneEffect):
    key = ECHO_ZONE

    def __init__(
        self, content: ContentRegistry, stats: StatsSystem, afflictions: AfflictionSystem
    ) -> None:
        self._content = content
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The blow only lands when the zone runs out."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        striker = world.actor(zone.owner_eid)
        if striker is None or not striker.alive:
            return
        element = self._content.monsters[striker.monster.kind].element
        for victim in world.party():
            if zone.covers(victim.position.point):
                stats = self._stats.derive(victim)
                power = IncomingHitRules.blow(striker.combat.base_attack + 1, element, stats)
                dealt = self._afflictions.harm(
                    world, striker, victim, power, events, "Echoing blow"
                )
                blow = f"The {striker.name}'s blow echoes and hits {EchoRules.victim(victim)}"
                world.log(f"{blow} for {dealt}.", heard=True)
