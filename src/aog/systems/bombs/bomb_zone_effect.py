"""
Classes or Structs:
    BombZoneEffect: Explodes when its zone runs out and hurts everyone on it.

Purpose:
    This module resolves the bombs that goblins throw.
    Monsters caught in the blast are hurt as well, so the player can lure them into it.
    The bomb goes off even when its thrower has died.

Description:
    BombZoneEffect is a Strategy registered in the ZoneEffectRegistry.
    The Defense of each victim softens the damage, and AfflictionSystem deals it.
    A BombExplodedEvent tells the effects and audio layers where it went off.
"""
from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.bomb_exploded_event import BombExplodedEvent
from aog.systems.afflictions.affliction_system import AfflictionSystem
from aog.systems.bombs.constants import BOMB_PCT, BOMB_RADIUS, BOMB_ZONE
from aog.systems.defense_rules import DefenseRules
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.noise_system import NoiseSystem
from aog.systems.stats_system import StatsSystem
from aog.systems.traits.incoming_hit_rules import IncomingHitRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class BombZoneEffect(BaseZoneEffect):
    key = BOMB_ZONE

    def __init__(self, stats: StatsSystem, afflictions: AfflictionSystem) -> None:
        self._stats = stats
        self._afflictions = afflictions

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        """The fuse is still burning."""

    def on_expire(self, world: World, zone: GroundZone, events: list[BaseEvent]) -> None:
        x, y = int(zone.data["x"]), int(zone.data["y"])
        events.append(BombExplodedEvent(x, y, BOMB_RADIUS, zone.color))
        NoiseSystem.ring(world, (x, y), events)
        raw = zone.power * BOMB_PCT // 100
        for victim in (*world.party(), *world.monsters()):
            if not victim.alive or not zone.covers(victim.position.point):
                continue
            thrower = world.actor(zone.owner_eid) or victim
            if victim.is_player:
                power = IncomingHitRules.blow(raw, "", self._stats.derive(victim))
                name = EchoRules.victim(victim)
            else:
                power = DefenseRules.hit(raw, self._stats.defense(victim))
                name = f"the {victim.name}"
                victim.awareness.notice(world.player.position.point)
            dealt = self._afflictions.harm(world, thrower, victim, power, events, "Bomb")
            if victim.is_player or world.spotted(victim):
                world.log(f"The bomb hits {name} for {dealt}.", heard=True)
