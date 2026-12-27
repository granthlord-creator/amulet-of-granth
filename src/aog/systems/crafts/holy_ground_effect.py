"""
Classes or Structs:
    HolyGroundEffect: Blessed floor that burns the enemies standing on it.

Purpose:
    This module makes a Paladin's Holy Ground hurt whoever fights on it.
    Undead and cultists burn twice as much as other enemies.
    The protection it gives the hero lives in GuardRules, because every hit passes there.

Description:
    HolyGroundEffect is a zone Strategy registered with the ZoneEffectRegistry.
    The zone's power is the burn of one turn, worked out from the hero's health when it is laid.
    OutgoingDamageRules decides who counts as unholy.
"""

from __future__ import annotations

from aog.core.base_event import BaseEvent
from aog.ecs.entity import Entity
from aog.ecs.ground_zone import GroundZone
from aog.ecs.world import World
from aog.events.damage_ticked_event import DamageTickedEvent
from aog.systems.crafts.constants import HOLY_FOE_MULT, HOLY_ZONE
from aog.systems.crafts.holy_ground_rules import HolyGroundRules
from aog.systems.death_system import DeathSystem
from aog.systems.echo.echo_rules import EchoRules
from aog.systems.traits.outgoing_damage_rules import OutgoingDamageRules
from aog.systems.zones.base_zone_effect import BaseZoneEffect


class HolyGroundEffect(BaseZoneEffect):
    key = HOLY_ZONE

    def __init__(self, outgoing: OutgoingDamageRules, death: DeathSystem) -> None:
        self._outgoing = outgoing
        self._death = death

    def on_tick(
        self, world: World, zone: GroundZone, victim: Entity, events: list[BaseEvent]
    ) -> None:
        if zone.power <= 0:
            return
        owner = world.actor(zone.owner_eid) or world.hero
        unholy = self._outgoing.is_holy_target(victim)
        burn = EchoRules.dealt(owner, zone.power * (HOLY_FOE_MULT if unholy else 1))
        victim.health.hp -= burn
        victim.awareness.notice(owner.position.point)
        events.append(DamageTickedEvent(victim.eid, burn, "holy"))
        if victim.health.hp <= 0:
            self._death.kill(world, victim, events)

    def on_turn(self, world: World, zone: GroundZone) -> None:
        HolyGroundRules.age(world, zone)
